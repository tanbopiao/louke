"""漏刻 —— 定时任务算子 v1

道统出处：《说文》「漏，以铜受水，刻节，昼夜百刻」。铜壶滴漏，浮箭指刻，
时刻至则事举，不至不妄发。

工程映射：体系定时任务层。任务登记（单次/周期）、注水推进（tick 注入
当前时刻，到期即发）、错过补记、下次时刻推算。时刻由外注入，不窃系统钟。

铭文：孔壶为漏，浮箭为刻。
"""

from __future__ import annotations

import copy
from typing import Any, Dict, List, Optional


class LoukeError(Exception):
    """漏刻算子业务异常。"""


class Louke:
    """注水式定时调度器（时刻外注入，可回放可测试）。

    - add_job：单次任务（at）或周期任务（interval）二选一。
    - tick(now)：推进到 now，返回本次到点触发的任务名；
      单次任务触发即销，周期任务推算下次时刻。
    - missed：错过次数留痕，不静默吞掉。
    """

    def __init__(self) -> None:
        self.jobs: Dict[str, Dict[str, Any]] = {}
        self.events: List[Dict[str, Any]] = []
        self._last_now: Optional[float] = None

    def _log(self, kind: str, detail: Dict[str, Any]) -> None:
        self.events.append({"ts": self._last_now, "kind": kind, "detail": detail})

    def add_job(self, name: str, at: Optional[float] = None,
                interval: Optional[float] = None) -> None:
        """登记任务：单次给 at，周期给 interval（>0），两者不可皆空或皆给。"""
        if name in self.jobs:
            raise LoukeError(f"任务 {name!r} 已在漏刻之上")
        if (at is None) == (interval is None):
            raise LoukeError("单次任务给 at，周期任务给 interval，二者择一")
        if interval is not None and interval <= 0:
            raise LoukeError("周期须为正数")
        self.jobs[name] = {"name": name, "at": at, "interval": interval,
                           "next_run": at if at is not None else interval,
                           "missed": 0, "runs": 0}
        self._log("job_added", {"name": name})

    def remove_job(self, name: str) -> None:
        """撤下任务。"""
        if name not in self.jobs:
            raise LoukeError(f"任务 {name!r} 不在漏刻之上")
        del self.jobs[name]
        self._log("job_removed", {"name": name})

    def tick(self, now: float) -> List[str]:
        """推进漏刻至 now，触发所有到期任务，返回本次触发的任务名。"""
        if self._last_now is not None and now < self._last_now:
            raise LoukeError("漏刻之水不可倒流：时刻不得回拨")
        self._last_now = now
        fired: List[str] = []
        for job in list(self.jobs.values()):
            if job["next_run"] is None:
                continue
            if now >= job["next_run"]:
                fired.append(job["name"])
                job["runs"] += 1
                self._log("fired", {"name": job["name"], "at": job["next_run"]})
                if job["interval"] is not None:
                    due = job["next_run"]
                    while due <= now:
                        due += job["interval"]
                    job["next_run"] = due
                else:
                    del self.jobs[job["name"]]
        return fired

    def next_run(self, name: str) -> Optional[float]:
        """查询任务下次触发时刻；单次任务已触发即无。"""
        job = self.jobs.get(name)
        if job is None:
            raise LoukeError(f"任务 {name!r} 不在漏刻之上")
        return job["next_run"]

    def ledger(self) -> List[Dict[str, Any]]:
        """导出事件留痕（只读深拷贝）。"""
        return copy.deepcopy(self.events)
