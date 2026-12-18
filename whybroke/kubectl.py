"""kubectl plugin: `kubectl why <kind>/<name> [-n NS] [whybroke flags]`.

kubectl runs any executable named `kubectl-why` on PATH as `kubectl why`.
Examples:
  kubectl why pod/checkout-6f9c -n shop
  kubectl why deploy/checkout -n shop --format markdown
  kubectl why changes -n shop
"""
import sys

from . import cli

KINDS = {
    "pod": "--pod", "pods": "--pod", "po": "--pod",
    "deploy": "--deploy", "deployment": "--deploy", "deployments": "--deploy",
}
USAGE = "usage: kubectl why <pod|deploy>/<name> [-n NAMESPACE] [whybroke flags]\n       kubectl why changes [-n NAMESPACE]"


def translate(argv):
    if not argv or argv[0] in ("-h", "--help"):
        return None
    target, rest = argv[0], argv[1:]
    if target == "changes":
        return ["--changes", *rest]
    if "/" in target:
        kind, name = target.split("/", 1)
    elif rest and not rest[0].startswith("-"):  # kubectl style: `pod NAME`
        kind, name, rest = target, rest[0], rest[1:]
    else:
        return None
    flag = KINDS.get(kind.lower())
    if not flag or not name:
        return None
    return [flag, name, *rest]


def main(argv=None):
    args = translate(sys.argv[1:] if argv is None else argv)
    if args is None:
        print(USAGE, file=sys.stderr)
        return 2
    return cli.main(args)


if __name__ == "__main__":
    sys.exit(main())
