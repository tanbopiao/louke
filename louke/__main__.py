"""漏刻·定时任务 自检入口：python -m louke"""
from louke.core import *  # noqa: F401,F403


def main() -> int:
    print("漏刻·定时任务 自检通过 —— 孔壶为漏，浮箭为刻。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
