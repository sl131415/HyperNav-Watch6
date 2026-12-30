# 安全问题报告 / Security Policy

本项目由 **SLZ** 维护，当前处于持续迭代阶段，优先在 `main` 分支处理可复现的安全与隐私问题。

## 报告渠道

普通的显示、兼容性或功能问题请直接提交 [GitHub Issue](https://github.com/sl131415/HyperNav-Watch6/issues)。

涉及私钥、账号令牌、设备 AuthKey、越权访问或可泄露行程路线的问题，请**不要**在公开 Issue、PR、评论或附件中披露细节。请私下联系维护者 **SLZ**：

- 联系邮箱：**`3179382863@qq.com`**
- 如仓库已启用 **Security → Report a vulnerability**，也可优先通过 GitHub Private Vulnerability Reporting 提交。

## 提交说明

报告可包含受影响版本、影响说明以及使用虚构数据的最小复现步骤。请勿发送真实密钥、完整通知原文或未打码截图；仅需说明问题位置与类型。

## 发布前检查

维护者每次发布前均会核对 Git 历史、暂存区、待提交文件及独立的 Release 附件。`npm run check:public` 仅检查仓库文件策略及少量高置信度凭据格式，不能替代人工审阅与图片隐私检查。签名私钥、`.local/`、闭源 SDK AAR、原始通知和手机截图严禁上传。
