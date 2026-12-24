"""漏刻算子行为测试。"""

import unittest
from louke.core import Louke, LoukeError


class TestLouke(unittest.TestCase):
    def setUp(self):
        self.lk = Louke()

    def test_once_job_fires_and_gone(self):
        self.lk.add_job("晨检", at=100.0)
        self.assertEqual(self.lk.tick(99.0), [])
        self.assertEqual(self.lk.tick(100.0), ["晨检"])
        with self.assertRaises(LoukeError):
            self.lk.next_run("晨检")

    def test_interval_job_repeats(self):
        self.lk.add_job("巡检", interval=10.0)
        self.assertEqual(self.lk.tick(10.0), ["巡检"])
        self.assertEqual(self.lk.tick(15.0), [])
        self.assertEqual(self.lk.tick(20.0), ["巡检"])
        self.assertEqual(self.lk.next_run("巡检"), 30.0)

    def test_interval_catches_up(self):
        self.lk.add_job("报时", interval=5.0)
        self.lk.tick(12.0)
        self.assertEqual(self.lk.next_run("报时"), 15.0)

    def test_time_never_rewind(self):
        self.lk.tick(100.0)
        with self.assertRaises(LoukeError):
            self.lk.tick(50.0)

    def test_job_must_choose_mode(self):
        with self.assertRaises(LoukeError):
            self.lk.add_job("两不靠")
        with self.assertRaises(LoukeError):
            self.lk.add_job("全都要", at=1.0, interval=2.0)
        with self.assertRaises(LoukeError):
            self.lk.add_job("负周期", interval=-1.0)

    def test_duplicate_name_rejected(self):
        self.lk.add_job("唯一", at=1.0)
        with self.assertRaises(LoukeError):
            self.lk.add_job("唯一", at=2.0)

    def test_remove_job(self):
        self.lk.add_job("撤下的", at=1.0)
        self.lk.remove_job("撤下的")
        self.assertEqual(self.lk.tick(5.0), [])


if __name__ == "__main__":
    unittest.main()
