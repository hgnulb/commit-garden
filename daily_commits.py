#!/usr/bin/env python3
import argparse
import json
import logging
import os
import subprocess
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

load_dotenv()

TZ = ZoneInfo("Asia/Shanghai")
logger = logging.getLogger(__name__)


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def calendar():
    token = os.environ.get("PROJECT_ACCESS_TOKEN")
    if not token:
        raise ValueError("缺少 PROJECT_ACCESS_TOKEN")
    query = """
    query {
      user(login: "hgnulb") {
        contributionsCollection {
          contributionCalendar {
            weeks {
              contributionDays { date contributionCount contributionLevel }
            }
          }
        }
      }
    }
    """
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors"):
        raise ValueError(result["errors"][0]["message"])
    weeks = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = {day["date"]: (day["contributionCount"], day["contributionLevel"])
            for week in weeks for day in week["contributionDays"]}
    if len(days) < 300:
        raise ValueError("贡献图不完整，停止执行")
    return days


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="只读取页面")
    args = parser.parse_args()
    os.environ["TZ"] = "Asia/Shanghai"
    if not args.check:
        branch = git("branch", "--show-current")
        if not branch or git("status", "--porcelain"):
            raise ValueError("请切换到默认分支并保持工作区干净")
        git("fetch", "origin", branch)
        git("merge", "--ff-only", f"origin/{branch}")
        if git("rev-parse", "HEAD") != git("rev-parse", f"origin/{branch}"):
            raise ValueError("请先处理已有的未推送提交")
    today = datetime.now(TZ).date().isoformat()
    days = calendar()
    visible, level = days[today]
    colors = {"NONE": "无贡献", "FIRST_QUARTILE": "浅绿色",
              "SECOND_QUARTILE": "中浅绿色", "THIRD_QUARTILE": "中深绿色",
              "FOURTH_QUARTILE": "最深绿色"}
    logger.info("hgnulb 今日贡献：%s，颜色：%s", visible, colors[level])
    if level == "FOURTH_QUARTILE":
        logger.info("已是最深绿色，跳过")
        return
    target = max(count for count, _ in days.values())
    logger.info("自动提交目标：%s", target)
    if args.check:
        return
    email = git("config", "user.email")
    rows = git("log", "--format=%aI%x09%ae%x09%s", "--", ".activity").splitlines()
    done = sum(date[:10] == today and author == email and subject.startswith("update: ")
               for date, author, subject in (row.split("\t", 2) for row in rows))
    logger.info("本仓库今天已提交 %s 次", done)
    if done >= target:
        logger.info("已补到目标，等待页面更新；尚未确认最深绿色")
        return
    made = 0
    for _ in range(target - done):
        now = datetime.now(TZ)
        if now.date().isoformat() != today:
            break
        with open(".activity", "a") as activity:
            activity.write(now.isoformat() + "\n")
        git("add", "--", ".activity")
        git("commit", "-m", f"update: {now:%Y-%m-%d %H:%M:%S}")
        made += 1
    if made:
        git("push", "origin", f"HEAD:{branch}")
        logger.info("已推送 %s 个提交，下次调度重新检查颜色", made)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S%z",
    )
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        logger.error("执行失败：%s", error)
        raise SystemExit(1)
