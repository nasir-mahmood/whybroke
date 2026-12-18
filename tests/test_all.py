"""whybroke tests: patterns, redaction, guard, CLI, demos. Run: python3 -m unittest discover tests"""
import io
import json
import re
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from whybroke import cli, patterns  # noqa: E402
from whybroke.guard import is_safe  # noqa: E402
from whybroke.redact import redact  # noqa: E402

PATS = patterns.load()


class Patterns(unittest.TestCase):
    def test_every_pattern_matches_its_own_example(self):
        for p in PATS:
            ids = [h["id"] for h in patterns.match(p["example"], PATS)]
            self.assertIn(p["id"], ids, f"{p['id']} does not match its example")

    def test_pattern_fields(self):
        for p in PATS:
            for k in ("id", "title", "cause", "check", "fix", "prevent", "learn", "example"):
                self.assertTrue(p.get(k), f"{p['id']} missing {k}")
            self.assertIn(p["confidence"], ("high", "medium", "low"))

    def test_unique_ids_and_all_areas(self):
        ids = [p["id"] for p in PATS]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual({p["area"] for p in PATS}, set(patterns.AREAS))

    def test_playbook_per_area(self):
        for a in patterns.AREAS + ["method"]:
            self.assertTrue((ROOT / "whybroke/playbooks" / f"{a}.md").exists(), a)


SECRETS = {
    "aws": "AKIA" + "IOSFODNN7EXAMPLE",
    "gh": "ghp_" + "a" * 36,
    "jwt": "eyJ" + "hbGciOiJIUzI1NiJ9" + ".eyJzdWIiOiIxMjM0NTY3ODkwIn0" + ".SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV",
    "pw": "password=" + "Sup3rS3cretValue",
    "url": "postgres://app:" + "hunter2hunter2" + "@db:5432/app",
    "azure": "DefaultEndpointsProtocol=https;AccountName=sa;AccountKey=" + "QUJD" * 10 + "==",
    "sas": "https://sa.blob.core.windows.net/c?sv=2022&sig=" + "abcDEF123%2B" * 4,
    "pk": "-----BEGIN " + "PRIVATE KEY-----\nMIIEvQIBADANBg\n-----END " + "PRIVATE KEY-----",
    "bearer": "Authorization: Bearer " + "abc.def.ghi" * 3,
}


class Redaction(unittest.TestCase):
    def test_no_secret_survives(self):
        text = "\n".join(f"{k}: {v}" for k, v in SECRETS.items())
        out = redact(text)
        for k, v in SECRETS.items():
            core = max(re.findall(r"[A-Za-z0-9%+/.]{8,}", v.replace("DefaultEndpointsProtocol", "")), key=len)[-12:]
            self.assertNotIn(core, out, f"{k} leaked")

    def test_k8s_secret_data_removed(self):
        y = "apiVersion: v1\nkind: Secret\nmetadata:\n  name: x\ndata:\n  password: c2VjcmV0c2VjcmV0\n  user: YWRtaW4=\n"
        self.assertNotIn("c2VjcmV0c2VjcmV0", redact(y))

    def test_normal_text_kept(self):
        t = "Exit Code: 137\nReason: OOMKilled"
        self.assertEqual(redact(t), t)


class Guard(unittest.TestCase):
    BLOCK = ["kubectl delete pod x", "kubectl rollout restart deploy/x", "kubectl exec -it x -- sh", "kubectl apply -f a.yaml",
             "helm upgrade x ./c", "helm rollback x 3", "terraform apply", "terraform destroy -auto-approve", "terraform state rm a.b",
             "argocd app sync web", "aws ec2 terminate-instances --instance-ids i-1", "aws s3 rm s3://b/k",
             "gcloud compute instances delete vm", "az vm delete -n vm -g rg", "docker system prune -af",
             "kubectl get secret db -o yaml", "aws secretsmanager get-secret-value --secret-id x", "kubectl get pods; kubectl delete pod y"]
    ALLOW = ["kubectl get pods -A", "kubectl describe pod x -n y", "kubectl logs x --previous", "helm history web", "helm status web",
             "terraform validate", "terraform plan", "aws sts get-caller-identity", "gh run view 1 --log-failed", "dig example.com",
             "openssl s_client -connect a:443", "kubectl get pods | grep api"]

    def test_block(self):
        for c in self.BLOCK:
            self.assertFalse(is_safe(c)[0], c)
            self.assertFalse(is_safe(c, strict=False)[0], f"hook mode: {c}")

    def test_allow(self):
        for c in self.ALLOW:
            self.assertTrue(is_safe(c)[0], c)

    def test_hook_does_not_block_everyday_work(self):
        for c in ["git commit -m x", "rm -rf build", "npm test"]:
            self.assertTrue(is_safe(c, strict=False)[0], c)

    def test_hook_script(self):
        r = subprocess.run([sys.executable, str(ROOT / "hooks/guard_hook.py")], input=json.dumps({"tool_input": {"command": "kubectl delete ns prod"}}),
                           capture_output=True, text=True)
        self.assertIn('"deny"', r.stdout)
        r = subprocess.run([sys.executable, str(ROOT / "hooks/guard_hook.py")], input=json.dumps({"tool_input": {"command": "kubectl get pods"}}),
                           capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "")


EXPECT = {"k8s-oomkilled": "k8s-oomkilled", "k8s-config-missing": "k8s-config-missing", "ci-oidc": "ci-oidc", "ci-deps": "ci-deps-conflict",
          "tf-replace": "tf-replace", "tf-lock": "tf-state-lock", "dns-timeout": "net-dns-timeout", "tls-expired": "tls-expired",
          "perf-throttle": "perf-cpu-throttle", "helm-pending": "helm-pending", "az-authz": "az-authz", "docker-copy": "dk-copy-missing"}


class Demos(unittest.TestCase):
    def test_demo_top_pattern(self):
        for demo, pid in EXPECT.items():
            raw = (ROOT / "whybroke/demo" / f"{demo}.log").read_text()
            hits = [h["id"] for h in patterns.match(raw, PATS)]
            self.assertIn(pid, hits[:3], f"{demo}: got {hits[:3]}")

    def test_cli_offline_json(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            cli.main(["--demo", "k8s-oomkilled", "--offline", "--format", "json"])
        d = json.loads(buf.getvalue())
        self.assertEqual(d["area"], "kubernetes")
        self.assertTrue(d["causes"] and d["fix"] and d["prevent"] and d["learn"])

    def test_cli_markdown(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            cli.main(["--demo", "tf-replace", "--offline", "--format", "markdown"])
        self.assertIn("forces replacement", buf.getvalue())


class KubectlPlugin(unittest.TestCase):
    def test_translate(self):
        from whybroke.kubectl import translate
        self.assertEqual(translate(["pod/x", "-n", "shop"]), ["--pod", "x", "-n", "shop"])
        self.assertEqual(translate(["deploy", "api", "--offline"]), ["--deploy", "api", "--offline"])
        self.assertEqual(translate(["changes", "-n", "a"]), ["--changes", "-n", "a"])
        self.assertIsNone(translate(["secret/x"]))
        self.assertIsNone(translate([]))


if __name__ == "__main__":
    unittest.main()
