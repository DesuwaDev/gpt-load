exec(open('E:/ai/gpt-load/.gotmp/align-gemini.py',encoding='utf-8').read().split("p='third_party/cpaembedded/embedded/geminicli.go'")[0])
p='internal/subscription/runtime/runtime.go'
edit(p,'type LocalCallbackSpec struct {\n\tRedirectURI string\n}','type LocalCallbackSpec struct {\n\tRedirectURI string\n ManualOnly bool\n}')
edit(p,'func validateLocalCallbackSpec(spec LocalCallbackSpec) (LocalCallbackSpec, error) {','''func validateLocalCallbackSpec(spec LocalCallbackSpec) (LocalCallbackSpec, error) {
 if spec.ManualOnly {
  parsed,err:=url.Parse(spec.RedirectURI)
  if err!=nil || parsed.Scheme!="https" || parsed.Host=="" || parsed.User!=nil || parsed.Opaque!="" || parsed.RawQuery!="" || parsed.Fragment!="" || parsed.Path=="" || parsed.EscapedPath()!=parsed.Path { return LocalCallbackSpec{}, errors.New("invalid manual OAuth redirect URI") }
  return spec,nil
 }''')
p='internal/subscription/providers/geminicli/driver.go'
edit(p,'subscriptionruntime.LocalCallbackSpec{RedirectURI: RedirectURI}', 'subscriptionruntime.LocalCallbackSpec{RedirectURI: RedirectURI, ManualOnly:true}')
p='internal/control/oauth_callback.go'
edit(p,'func (manager *OAuthCallbackManager) EnsureStarted(spec subscriptionruntime.LocalCallbackSpec) error {','func (manager *OAuthCallbackManager) EnsureStarted(spec subscriptionruntime.LocalCallbackSpec) error {\n if spec.ManualOnly { return nil }')
edit(p,'!strings.EqualFold(parsed.Scheme, "http") ||\n\t\tparsed.User', '!strings.EqualFold(parsed.Scheme, expected.Scheme) ||\n\t\tparsed.User')
# The Google authcode page also exposes a copyable authorization code, bound to the encrypted PKCE session.
edit(p,'expected, err := url.Parse(spec.RedirectURI)','''if spec.ManualOnly && !strings.ContainsAny(raw, ":/?#&= \\t\\r\\n") {
  return oauthCallbackParameters{Code:raw},nil
 }
 expected, err := url.Parse(spec.RedirectURI)''')
edit(p,'return parseOAuthCallbackQuery(parsed.Query())','''query:=parsed.Query()
 if spec.ManualOnly && len(query["state"])==0 {
  if values:=query["code"]; len(values)==1 && values[0]!="" && len(query["error"])==0 { return oauthCallbackParameters{Code:values[0]},nil }
 }
 return parseOAuthCallbackQuery(query)''')
p='internal/control/server.go'
edit(p,'if err := s.service.oauthCallback.EnsureStarted(subscriptionruntime.LocalCallbackSpec{RedirectURI: result.RedirectURI}); err != nil {','callback, _ := s.service.subscriptions.LocalCallback(channel.ID(request.ChannelID))\n if err := s.service.oauthCallback.EnsureStarted(callback); err != nil {')
p='internal/control/credential_stages.go'
edit(p,'if callback.ProviderError != "" {','''if callbackSpec.ManualOnly && callback.State=="" {
  plain,decryptErr:=s.encryption.Decrypt(row.EncryptedPayload)
  if decryptErr!=nil { return CredentialStageResult{}, app_errors.ErrAuthorizationStateInvalid }
  payload,decodeErr:=decodeStagedAuthorizationPayload(row.PayloadSchemaVersion,[]byte(plain))
  if decodeErr!=nil || payload.State=="" || len(payload.DriverState)==0 { return CredentialStageResult{}, app_errors.ErrAuthorizationStateInvalid }
  callback.State=payload.State
 }
 if callback.ProviderError != "" {''')
# Local quota statistics are passed explicitly into the provider; a missing reader never becomes fake zero usage.
write('internal/subscription/providers/geminicli/local_quota.go','''package geminicli

import (
 "context"
 "time"
 _ "time/tzdata"
 providerobservation "gpt-load/internal/subscription/providers/observation"
)

type LocalQuotaUsage struct { Start, Reset time.Time; Requests int64; Known bool }
type localQuotaUsageKey struct{}
func WithLocalQuotaUsage(ctx context.Context, windows []LocalQuotaUsage) context.Context { return context.WithValue(ctx,localQuotaUsageKey{},windows) }
func LocalQuotaUsageWindows(now time.Time) []LocalQuotaUsage {
 loc,err:=time.LoadLocation("America/Los_Angeles"); if err!=nil { loc=time.FixedZone("PST",-8*3600) }
 local:=now.In(loc); day:=time.Date(local.Year(),local.Month(),local.Day(),0,0,0,0,loc)
 minute:=now.Truncate(time.Minute)
 return []LocalQuotaUsage{{Start:day,Reset:day.Add(24*time.Hour)},{Start:minute,Reset:minute.Add(time.Minute)}}
}
func localQuotaWindows(ctx context.Context, tier string) ([]providerobservation.QuotaWindow,bool) {
 usage,ok:=ctx.Value(localQuotaUsageKey{}).([]LocalQuotaUsage); if !ok || len(usage)!=2 { return []providerobservation.QuotaWindow{},false }
 daily,minute:=1500.0,120.0
 switch tier { case "gcp_enterprise", "google_ai_ultra": daily=2000; case "google_one_free":daily=1000;minute=60 }
 windows:=make([]providerobservation.QuotaWindow,0,2); complete:=true
 for index,local:=range usage {
  id,label,limit:="shared_daily","RPD (local)",daily
  if index==1 { id,label,limit="shared_minute","RPM (local)",minute }
  seconds,reset:=int64(local.Reset.Sub(local.Start)/time.Second),local.Reset.UnixMilli()
  window:=providerobservation.QuotaWindow{ID:id,Label:label,Scope:"account",Unit:"requests",Limit:&limit,ResetAtMS:&reset,WindowSeconds:&seconds,State:"unknown",IsPrimary:index==0}
  if local.Known { used:=float64(local.Requests); remaining:=max(0,limit-used); utilization:=used/limit; window.Used=&used;window.Remaining=&remaining;window.Utilization=&utilization;window.State="available";if remaining==0 {window.State="exhausted"} } else {complete=false}
  windows=append(windows,window)
 }
 return windows,complete
}
''')
p='internal/subscription/providers/geminicli/driver.go'
edit(p,'"math"\n','')
edit(p,'const quotaScopeModel = "model"','const quotaScopeAccount = "account"')
start='payload, err := normalizeObservation(value.Email, observed)'; end='func runtimeUpstreamError('
section(p,start,end,'''windows,complete:=localQuotaWindows(ctx,observed.TierID)
 snapshot:=providerobservation.Snapshot{Plan:geminiCLIPlan(observed.TierID),Account:&providerobservation.AccountSummary{Email:value.Email},QuotaWindows:windows}
 payload,err:=json.Marshal(snapshot)
 if err!=nil { return subscriptionruntime.Observation{},err }
 result:=subscriptionruntime.Observation{Payload:payload,AccountObserved:true,QuotaObserved:complete,Partial:len(windows)>0 && !complete}
 if len(windows)>0 { result.ObservedQuotaScopes=[]string{quotaScopeAccount} }
 return result,nil
}
''')
# Remove the old upstream-quota normalizer while keeping tier display normalization.
section(p,'func normalizeObservation(', 'func geminiCLIPlan(', '')
edit(p,'case "standard-tier":','case "standard-tier", "gcp_standard":')
edit(p,'case "enterprise-tier":','case "enterprise-tier", "gcp_enterprise":')
edit(p,'case "g1-pro-tier":','case "g1-pro-tier", "google_ai_pro":')
edit(p,'case "g1-ultra-tier":','case "g1-ultra-tier", "google_ai_ultra":')
edit(p,'case "free-tier":','case "free-tier", "google_one_free":')
p='internal/control/credential_observations.go'
edit(p,'providerobservation "gpt-load/internal/subscription/providers/observation"','providerobservation "gpt-load/internal/subscription/providers/observation"\n "gpt-load/internal/subscription/providers/geminicli"')
edit(p,'observation, observeErr := s.observeSubscriptionAccount(observeContext, channelID, preparedCredential, target)','''if channelID==channel.GeminiCLI {
  windows:=geminicli.LocalQuotaUsageWindows(now)
  for index,window:=range windows {
   if s.credentialWindowUsage==nil { continue }
   source:=requestlog.CredentialWindowUsageSourceHourlyStats
   if index==1 { source=requestlog.CredentialWindowUsageSourceRequestLogs }
   usage,usageErr:=s.credentialWindowUsage.QueryCredentialWindowUsage(observeContext,requestlog.CredentialWindowUsageQuery{CredentialID:credentialID,FromMS:window.Start.UnixMilli(),ToMS:max(now.UnixMilli()+1,window.Start.UnixMilli()+1),Source:source})
   if usageErr!=nil { return CredentialObservationResponse{},usageErr }
   windows[index].Requests=usage.SuccessCount;windows[index].Known=usage.DataComplete
  }
  observeContext=geminicli.WithLocalQuotaUsage(observeContext,windows)
 }
 observation, observeErr := s.observeSubscriptionAccount(observeContext, channelID, preparedCredential, target)''')
# Preserve Google One's separate selectable catalog when it is explicitly imported as that OAuth type.
p='third_party/cpaembedded/embedded/geminicli_models.go'
edit(p,'return append([]string(nil), geminiCLISelectableModelIDs[:]...), nil','if credential.OAuthType=="google_one" { return []string{"gemini-2.5-flash","gemini-2.5-pro","gemini-2.0-flash"},nil }\n return append([]string(nil), geminiCLISelectableModelIDs[:]...), nil')