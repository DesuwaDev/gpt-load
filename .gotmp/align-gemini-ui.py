from pathlib import Path

def edit(path,old,new):
 p=Path(path);s=p.read_text(encoding='utf-8');assert old in s,(path,old[:60]);p.write_text(s.replace(old,new,1),encoding='utf-8',newline='\n')
p='web/src/frontends/modern/features/groups/SubscriptionCredentialStager.vue'
s=Path(p).read_text(encoding='utf-8');a=s.index('  let url: URL',s.index('async function callback('));b=s.index('  delete callbackErrors.value',a)
block=s[a:b]
block=block.replace('states.length !== 1 ||\n    !states[0]?.trim() ||','!(manualCode && states.length === 0) && (states.length !== 1 || !states[0]?.trim()) ||')
# The same PKCE-bound manual session can accept a Google auth code or final URL without state.
new='''  const manualCode = stage.redirectURI === 'https://codeassist.google.com/authcode'
  const rawCode = manualCode && value.length > 0 && !/[:?#&=\\s]/u.test(value)
  if (new TextEncoder().encode(value).length > 16 * 1024) {
    callbackErrors.value[stage.id] = t('subscriptions.callbackInvalid')
    return
  }
  if (!rawCode) {
'''+''.join('  '+line+'\n' for line in block.splitlines())+'  }\n'
s=s[:a]+new+s[b:];Path(p).write_text(s,encoding='utf-8',newline='\n')
p='web/src/frontends/modern/features/groups/SubscriptionAuthorization.vue'
edit(p,"const device = computed(() => props.stage.method === 'device_oauth')","const device = computed(() => props.stage.method === 'device_oauth')\nconst manualCode = computed(() => props.stage.redirectURI === 'https://codeassist.google.com/authcode')")
edit(p,"t(device ? 'subscriptions.deviceStep' : 'subscriptions.callbackStep')","t(device ? 'subscriptions.deviceStep' : manualCode ? 'subscriptions.googleCallbackStep' : 'subscriptions.callbackStep')")
pobj=Path(p);s=pobj.read_text(encoding='utf-8');s=s.replace("t('subscriptions.callbackHelp')","t(manualCode ? 'subscriptions.googleCallbackHelp' : 'subscriptions.callbackHelp')");pobj.write_text(s,encoding='utf-8',newline='\n')
p='web/src/frontends/modern/i18n/locales/subscriptions.ts'
for anchor,new in [
 ("  callbackStep: '粘贴完整回调地址',","  googleCallbackStep: '粘贴 Google 授权码或完整回调网址',\n  googleCallbackHelp: '在 Google 页面完成授权后，粘贴页面显示的授权码，或 codeassist.google.com/authcode 的完整网址。',"),
 ("  callbackStep: 'Paste the full callback URL',","  googleCallbackStep: 'Paste the Google authorization code or callback URL',\n  googleCallbackHelp: 'After authorizing with Google, paste the displayed code or the full codeassist.google.com/authcode URL.',"),
 ("  callbackStep: '完全なコールバック URL を貼り付け',","  googleCallbackStep: 'Google 認証コードまたは完全なコールバック URL を貼り付け',\n  googleCallbackHelp: 'Google で認証後、表示されたコード、または codeassist.google.com/authcode の完全な URL を貼り付けてください。',")]:edit(p,anchor,anchor+'\n'+new)
p='web/src/frontends/classic/features/import/SubscriptionCredentialStager.vue'
edit(p,"function callbackEndpoint(stage: CredentialStage): string {","function usesGoogleAuthCode(stage: CredentialStage): boolean {\n  return stage.redirect_uri === 'https://codeassist.google.com/authcode'\n}\n\nfunction callbackEndpoint(stage: CredentialStage): string {")
edit(p,": t('import.subscription.manualHint', { redirectUri: callbackEndpoint(stage) })",": usesGoogleAuthCode(stage) ? t('import.subscription.googleCallbackHelp') : t('import.subscription.manualHint', { redirectUri: callbackEndpoint(stage) })")
edit(p,":description=\"t('import.subscription.callbackHelp')\"",":description=\"t(usesGoogleAuthCode(stage) ? 'import.subscription.googleCallbackHelp' : 'import.subscription.callbackHelp')\"")
edit(p,'type="url"',':type="usesGoogleAuthCode(stage) ? \'text\' : \'url\'"')
for locale,message in [('zh-CN','完成 Google 授权后，粘贴页面显示的授权码，或 codeassist.google.com/authcode 的完整网址。'),('en-US','After authorizing with Google, paste the displayed code or the full codeassist.google.com/authcode URL.'),('ja-JP','Google で認証後、表示されたコード、または codeassist.google.com/authcode の完全な URL を貼り付けてください。')]:
 p=f'web/src/frontends/classic/i18n/locales/{locale}/import.ts';edit(p,'      callbackHelp:',f"      googleCallbackHelp: '{message}',\n      callbackHelp:")
p='internal/subscription/runtime/runtime.go';edit(p,'// LocalCallbackSpec declares one fixed loopback OAuth redirect endpoint.','// LocalCallbackSpec declares a fixed loopback redirect or a manual-only HTTPS auth-code page.')
p='internal/subscription/providers/importfile/importfile_test.go'
edit(p,'{"platform":"gemini","type":"oauth","credentials":{"refresh_token":"refresh"}},false','{"platform":"unsupported","type":"oauth","credentials":{"refresh_token":"refresh"}},false')
# Extend the existing import mapping table for the real sub2api credential shape.
edit(p,'\t\t\tname: "sub2api grok",','''            name: "sub2api gemini", format: "sub2api", channel: channel.GeminiCLI,
            raw: `{"platform":"gemini","type":"oauth","credentials":{"access_token":"access","refresh_token":"refresh","email":"a@example.test","project_id":"project","expires_at":1800000000,"oauth_type":"code_assist","tier_id":"gcp_enterprise","scope":"cloud-platform"}}`,
            want: map[string]any{"type":"gemini_cli","project_id":"project","oauth_type":"code_assist","tier_id":"gcp_enterprise","scope":"cloud-platform","expired":"2027-01-15T08:00:00Z"},
        },
        {
            name: "sub2api grok",''')
p='third_party/cpaembedded/embedded/geminicli_executor.go'
edit(p,'typeValue, codeValue := antigravityExecutionErrorFields(raw)','''insufficientScope := strings.Contains(strings.ToLower(string(raw)), "insufficient authentication scopes") || strings.Contains(strings.ToLower(string(raw)), "access_token_scope_insufficient")
 typeValue, codeValue := antigravityExecutionErrorFields(raw)
 if insufficientScope { codeValue = "ACCESS_TOKEN_SCOPE_INSUFFICIENT" }''')
edit(p,'status != http.StatusUnauthorized && status != http.StatusForbidden && status != http.StatusTooManyRequests,','status != http.StatusUnauthorized && (status != http.StatusForbidden || insufficientScope) && status != http.StatusTooManyRequests,')
p='internal/execution/cpa/gemini_cli_provider.go'
edit(p,'case status == http.StatusTooManyRequests:\n\t\tevidence.Hint = execution.FailureHintRateLimited','''case status == http.StatusTooManyRequests:
        evidence.Hint = execution.FailureHintRateLimited
        evidence.ReplaySafety = execution.ReplaySafetyRejectedBeforeProcessing
    case status == http.StatusForbidden:
        evidence.ReplaySafety = execution.ReplaySafetyRejectedBeforeProcessing
        evidence.ScopeHint = execution.ErrorScopeCredential''')