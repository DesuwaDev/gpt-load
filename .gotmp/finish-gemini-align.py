from pathlib import Path

def read(path): return Path(path).read_text(encoding='utf-8')
def write(path,s): Path(path).write_text(s,encoding='utf-8',newline='\n')
def edit(path,old,new):
 s=read(path)
 if old not in s: raise RuntimeError(f'anchor missing {path}: {old[:70]}')
 write(path,s.replace(old,new,1))

p='third_party/cpaembedded/embedded/geminicli_response.go'
edit(p,'\n\t"bytes"','')
p='third_party/cpaembedded/embedded/geminicli.go'
edit(p,'\n\tgeminiCLIVersion          = "0.21.0"','')
edit(p,'credential.Type = strings.ToLower(strings.TrimSpace(credential.Type))','''credential.Type = strings.ToLower(strings.TrimSpace(credential.Type))
 credential.OAuthType = strings.ToLower(strings.TrimSpace(credential.OAuthType))
 if credential.OAuthType == "" { credential.OAuthType = "code_assist" }
 credential.TierID = canonicalGeminiCLITier(credential.OAuthType, credential.TierID)
 credential.Scope = strings.TrimSpace(credential.Scope)''')
edit(p,'\tfor field, value := range map[string]string{','''if credential.OAuthType != "" && credential.OAuthType != "code_assist" && credential.OAuthType != "google_one" {
  return fmt.Errorf("Gemini CLI credential supports code_assist or google_one OAuth; AI Studio requires its own OAuth client")
 }
 if len(credential.Scope) > 16*1024 || strings.ContainsAny(credential.Scope, "\\r\\n\\x00") { return fmt.Errorf("credential scope is invalid") }
 if (credential.OAuthType == "" || credential.OAuthType == "code_assist") && credential.ProjectID == "" { return fmt.Errorf("credential project_id is required") }
 if len(credential.ProjectID) > 16*1024 || strings.ContainsAny(credential.ProjectID, "\\r\\n\\x00") { return fmt.Errorf("credential project_id is invalid") }
 for field, value := range map[string]string{''')
edit(p,'\n\t\t"project_id":    credential.ProjectID,','')
edit(p,'return "GeminiCLI/0.1.5 (Windows; AMD64)"\n\n','return "GeminiCLI/0.1.5 (Windows; AMD64)"\n')
p='third_party/cpaembedded/embedded/geminicli_tiers.go'
write(p,'''package embedded

import "strings"

// Canonical aliases and per-OAuth defaults match sub2api's GeminiOAuthService.
func canonicalGeminiCLITier(oauthType, tier string) string {
 tier = strings.ToLower(strings.TrimSpace(tier))
 if oauthType == "google_one" {
  switch tier {
  case "google_ai_pro", "ai_premium": return "google_ai_pro"
  case "google_ai_ultra", "google_one_unlimited": return "google_ai_ultra"
  default: return "google_one_free"
  }
 }
 switch tier {
 case "gcp_enterprise", "enterprise", "ultra", "ultra-tier": return "gcp_enterprise"
 default: return "gcp_standard"
 }
}
''')
p='third_party/cpaembedded/embedded/geminicli_oauth.go'
edit(p,'// RefreshGeminiCLICredentialOnce 在调用方上下文内只刷新一次，并确认 Google 仍识别为同一账号。','// RefreshGeminiCLICredentialOnce 刷新令牌并保留已验证的账号、项目与档位。')
edit(p,'\tprojectID, tierID, err := setupGeminiCLIProject(ctx, imported.AccessToken, imported.ProjectID, options)','''projectID, tierID := imported.ProjectID, imported.TierID
 if imported.OAuthType == "code_assist" {
  projectID, tierID, err = setupGeminiCLIProject(ctx, imported.AccessToken, imported.ProjectID, options)
 }''')
# Do not canonicalize an absent imported tier before project detection.
edit(p,'\timported, err := parseGeminiCLIImportedCredential(raw)','\timported, err := parseGeminiCLIImportedCredential(raw)')
edit(p,'\t\timported.AccessToken = token.AccessToken','\t\timported.AccessToken = token.AccessToken\n        if token.Scope != "" { imported.Scope = token.Scope }')
start=read(p).index('func geminiCLIOnboardTierID(')
end=read(p).index('\nfunc geminiCLIUnauthorized',start)
s=read(p)
s=s[:start]+'''func geminiCLIOnboardTierID(load map[string]any) string {
 tiers, _ := load["allowedTiers"].([]any)
 first := ""
 for _, raw := range tiers {
  tier, ok := raw.(map[string]any); if !ok { continue }
  id, _ := tier["id"].(string); id = strings.TrimSpace(id); if id == "" { continue }
  if first == "" { first = id }
  if tier["isDefault"] == true { return id }
 }
 if first != "" { return first }
 return "LEGACY"
}
''' + s[end:]
write(p,s)
edit(p,'\tif token, ok := root["token"].(map[string]any); ok {','''if credentials, ok := root["credentials"].(map[string]any); ok { sources = append(sources, credentials) }
 if token, ok := root["token"].(map[string]any); ok {''')
edit(p,'AccountID: geminiCLIImportString(root, "account_id"), Email: geminiCLIImportString(root, "email"),\n\t\tProjectID: geminiCLIImportString(root, "project_id"), LastRefresh: geminiCLIImportString(root, "last_refresh"),','AccountID: pick("account_id"), Email: pick("email"),\n        ProjectID: pick("project_id"), LastRefresh: pick("last_refresh"),')
edit(p,'\tfor _, value := range []string{credential.AccessToken,','''credential.OAuthType = strings.ToLower(strings.TrimSpace(credential.OAuthType))
 if credential.OAuthType == "" { credential.OAuthType = "code_assist" }
 if credential.OAuthType != "code_assist" && credential.OAuthType != "google_one" {
  return GeminiCLICredential{}, fmt.Errorf("Gemini CLI import supports code_assist and google_one; AI Studio uses a separate OAuth client")
 }
 for _, value := range []string{credential.AccessToken,''')
edit(p,'value, _ := source[key].(string)\n\treturn strings.TrimSpace(value)','''switch value := source[key].(type) {
 case string: return strings.TrimSpace(value)
 case json.Number: return value.String()
 default: return ""
 }''')
p='internal/control/oauth_callback.go'
edit(p,'!strings.ContainsAny(raw, ":/?#&= \\t\\r\\n")','!strings.ContainsAny(raw, ":?#&= \\t\\r\\n")')
p='internal/subscription/providers/importfile/cpa.go'
edit(p,'"expires_in", "timestamp", "expired", "expiry", "expiry_date", "last_refresh",','"expires_in", "timestamp", "expired", "expiry", "expiry_date", "expires_at", "last_refresh", "oauth_type", "tier_id", "scope",')
p='internal/subscription/providers/importfile/importfile.go'
edit(p,'\tcase channel.Grok:\n\t\tm.copyIdentity','''case channel.GeminiCLI:
  m.copyIdentity("account_id", []map[string]any{credentials, extra}, "account_id")
  m.copyIdentity("project_id", []map[string]any{credentials}, "project_id")
  for _, key := range []string{"oauth_type", "tier_id", "scope"} { m.copyString(key, credentials, key) }
 case channel.Grok:
  m.copyIdentity''')
# Change only the subscription platform mapping, not cpaChannel.
s=read(p); idx=s.index('func subscriptionChannel(')
s=s[:idx]+s[idx:].replace('case "antigravity":','case "gemini":\n        return channel.GeminiCLI\n    case "antigravity":',1);write(p,s)
# No-project Google One OAuth follows sub2api's direct native API path.
p='third_party/cpaembedded/embedded/geminicli_executor.go'
edit(p,'upstreamAction := action\n\tif action == "generateContent" {','codeAssist := transport.projectID != ""\n upstreamAction := action\n\tif codeAssist && action == "generateContent" {')
edit(p,'wrapped, err := wrapGeminiCLIRequest(action, model, transport.projectID, body)','''var wrapped []byte
 if codeAssist || action == "countTokens" {
  wrapped, err = wrapGeminiCLIRequest(action, model, transport.projectID, body)
 } else {
  wrapped, err = sanitizeGeminiCLIContents(body)
 }''')
edit(p,'if action == "countTokens" {\n\t\troot := transport.executionBase','if action == "countTokens" || !codeAssist {\n\t\troot := transport.executionBase')
edit(p,'target = root + "/v1beta/models/" + model + ":countTokens"','target = root + "/v1beta/models/" + model + ":" + upstreamAction')
edit(p,'\tswitch action {\n\tcase "streamGenerateContent":','\tif !codeAssist { return response, nil }\n\tswitch action {\n\tcase "streamGenerateContent":')
p='internal/subscription/providers/geminicli/driver.go'
edit(p,'// Observe 读取账号档位与各模型的每日剩余额度。','// Observe 根据已保存档位与本地成功请求统计生成共享的 RPD/RPM 展示窗口。')