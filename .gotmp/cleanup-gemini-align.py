from pathlib import Path

def edit(path,old,new):
 p=Path(path);s=p.read_text(encoding='utf-8');assert old in s,(path,old[:45]);p.write_text(s.replace(old,new,1),encoding='utf-8',newline='\n')
p='third_party/cpaembedded/embedded/geminicli_oauth.go'
s=Path(p).read_text(encoding='utf-8');a=s.index('func retrieveGeminiCLIQuota(');b=s.index('func geminiCLIMetadata(',a);s=s[:a]+s[b:];s=s.replace('\n\t"math"','').replace('\n\tRetrieveUserQuotaURL string','');a=s.index('// GeminiCLIQuotaBucket');b=s.index('// BeginGeminiCLIBrowserAuthorization',a);s=s[:a]+'''// GeminiCLIAccountObservation contains persisted, verified account metadata.
type GeminiCLIAccountObservation struct {
 TierID string
 AccountObserved bool
}

'''+s[b:];Path(p).write_text(s,encoding='utf-8',newline='\n')
p='third_party/cpaembedded/embedded/geminicli.go'
s=Path(p).read_text(encoding='utf-8').replace('\n\tRetrieveUserQuotaURL string','').replace('\n\t\tRetrieveUserQuotaURL: prefix + ":retrieveUserQuota",','').replace('&endpoints.OnboardUserURL, &endpoints.RetrieveUserQuotaURL,','&endpoints.OnboardUserURL,');Path(p).write_text(s,encoding='utf-8',newline='\n')
p='internal/subscription/providers/geminicli/geminicli.go'
s=Path(p).read_text(encoding='utf-8');a=s.index('type QuotaBucket struct');b=s.index('func IsDefinitiveRefreshRejection',a);s=s[:a]+'''type AccountObservation struct {
 TierID string
 AccountObserved bool
}

'''+s[b:];a=s.index('\tresult := AccountObservation{',s.index('func observeAccount('));b=s.index('\n}\n',a);s=s[:a]+'\treturn AccountObservation{TierID: value.TierID, AccountObserved: value.AccountObserved}, nil'+s[b:];s=s.replace('\n\toptions.RetrieveUserQuotaURL = endpoints.RetrieveUserQuotaURL','');Path(p).write_text(s,encoding='utf-8',newline='\n')
p='internal/subscription/providers/geminicli/driver.go';edit(p,'!observed.AccountObserved && !observed.QuotaObserved','!observed.AccountObserved')
p='third_party/cpaembedded/embedded/geminicli_models_test.go';edit(p,'RetrieveUserQuotaURL: upstream.URL + "/quota"','LoadCodeAssistURL: upstream.URL + "/load"')
p='third_party/cpaembedded/embedded/geminicli_oauth_test.go';edit(p,'r.Form.Get("redirect_uri") != GeminiCLIRedirectURI','r.Form.Get("redirect_uri") != GeminiCLIRedirectURI || r.Form.Get("code_verifier") != "fixture-verifier"');edit(p,'Code: "fresh-code"}','Code: "fresh-code", CodeVerifier: "fixture-verifier"}')
p='web/src/frontends/modern/features/groups/SubscriptionAuthorization.vue';edit(p,'const placeholder = computed(() =>\n  props.stage.redirectURI','const placeholder = computed(() =>\n  manualCode.value ? props.stage.redirectURI + \'?code=…\' : props.stage.redirectURI')
p='web/src/frontends/classic/features/import/SubscriptionCredentialStager.vue';edit(p,'function callbackPlaceholder(stage: CredentialStage): string {','function callbackPlaceholder(stage: CredentialStage): string {\n  if (usesGoogleAuthCode(stage)) return stage.redirect_uri + \'?code=...\'')
p='docs/channels/gemini-cli.md'
s=Path(p).read_text(encoding='utf-8');s=s.replace('| Code Assist token 计数 |','| AI Studio `countTokens`；失败时按 sub2 规则估算 |');s=s.replace('`retrieveUserQuota` 只用于额度展示，失败不会阻止选择或同步模型。','模型列表及账号卡片均不调用 `retrieveUserQuota`。');a=s.index('## 登录成功但缺少项目');s=s[:a]+'''## 与 sub2api 的 Code Assist 对齐

对照本地 `E:\\ai\\sub2api` 提交 `530c5e3a4`，本渠道采用以下相同行为：

| 环节 | 行为与参考代码 |
| --- | --- |
| OAuth | 内置 CLI client、`https://codeassist.google.com/authcode`、PKCE S256、离线授权、30 分钟会话；参考 `pkg/geminicli/oauth.go`、`constants.go` |
| 完成授权 | 可以粘贴 Google 显示的授权码或最终回调网址；PKCE verifier 加密存于当前授权会话，无 state 的输入只在该会话内完成 |
| 项目与档位 | `loadCodeAssist` 优先 paidTier，再 currentTier；新用户按默认/首个可用档位调用 onboardUser，最多 5 次、间隔 2 秒；已注册无项目和开通失败时查询 Resource Manager；参考 `service/gemini_oauth_service.go:fetchProjectID` |
| 请求标识 | 与参考相同的 `ANTIGRAVITY / PLATFORM_UNSPECIFIED / GEMINI` metadata 及 `GeminiCLI/0.1.5 (Windows; AMD64)` User-Agent |
| 导入与刷新 | 识别 sub2 导出的 `platform: gemini`；保留 project、oauth_type、tier_id、scope、过期时间；刷新保留已验证账号身份，不再依赖 userinfo 二次请求 |
| 模型 | Code Assist 使用同一份 17 项内置目录，含图片模型；导入的 Google One 类型使用参考的 3 项目录；参考 `handler/admin/account_handler.go`、`pkg/geminicli/models.go` |
| 请求封装 | Code Assist 使用 `{model, project, request}`；过滤空 parts，给缺少签名的 functionCall 添加同一 dummy thoughtSignature |
| 非流式生成 | 调用 `streamGenerateContent?alt=sse` 后合并候选内容、图片、工具、搜索元数据及最终 usage；参考 `service/gemini_messages_compat_service.go:ForwardNative` |
| token 计数 | 原生 AI Studio `countTokens`，失败时使用相同文本估算规则，不再调用不存在的 Code Assist countTokens 路由 |
| 额度卡片 | 档位默认 RPD/RPM + 本部署成功请求统计；参考 `service/gemini_quota.go`、`account_usage_service.go:getGeminiUsage` |

Code Assist Standard 为 1500 RPD / 120 RPM，Enterprise 为 2000 / 120；导入的 Google One Free、AI Pro、AI Ultra 分别为 1000/60、1500/120、2000/120。每日窗口按 America/Los_Angeles，分钟窗口按当前分钟。卡片标记 `(local)`：这些是本地统计与参考默认限额，不代表 Google 返回的余额，也不包含在其他客户端的消耗。统计数据缺失时显示未知，不填零冒充剩余额度。

项目发现只使用已有 ACTIVE 项目，优先 companion / Code Assist，其次 default，不会自动创建 GCP 项目或修改计费。导入凭据提供的 `project_id` 优先保留。没有可用项目时需创建或加入项目后重新授权，或导入带 `project_id` 的凭据文件。

GPT-Load 仍使用自己的加密凭据、请求统计、重试预算与故障切换设置；不会在 CPA 内叠加 sub2 的另一层自动重试。403（scope 不足除外）、429 及 5xx 交给现有网关策略处理，429 保留 Google RetryInfo 延迟；流已输出后不自动重放。sub2 的额度策略后台配置和 Google One Drive 存储档位探测不是本渠道的配置入口，当前保留导入档位并使用上述默认限额。

浏览器登录入口为 Code Assist；同时兼容导入使用内置 CLI client 的 Google One 凭据，无 project 时按参考走原生 API。AI Studio 自定义 OAuth client 与 Vertex service account 属于独立认证入口，不会把这些凭据当作 Code Assist 导入。首次登录/导入仍验证 userinfo，以满足 GPT-Load 的账号去重要求。
''';Path(p).write_text(s,encoding='utf-8',newline='\n')