# Commit Garden

通过 GitHub Actions 每 2 小时记录 10 次时间戳，每天约 120 次提交。

## 使用

```bash
make config                       # 配置 Git 用户
make push                         # 生成并推送 10 次提交
make push COMMIT_COUNT=10         # 自定义提交次数
```

`Makefile` 调用 `git_config.sh` 和 `git_push.sh` 完成配置、提交与推送。
