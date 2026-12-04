from pathlib import Path
root=Path('E:/ai/gpt-load')
def edit(path, old, new, count=1):
 p=root/path; s=p.read_text(encoding='utf-8'); n=s.count(old)
 if n!=count: raise RuntimeError(f'{path}: expected {count} anchors, got {n}: {old[:70]}')
 p.write_text(s.replace(old,new),encoding='utf-8',newline='\n')
def section(path,start,end,new):
 p=root/path; s=p.read_text(encoding='utf-8'); a=s.index(start); b=s.index(end,a); p.write_text(s[:a]+new+'\n\n'+s[b:],encoding='utf-8',newline='\n')
def write(path,s): (root/path).write_text(s,encoding='utf-8',newline='\n')
p='third_party/cpaembedded/embedded/geminicli.go'
edit(p,'GeminiCLIRedirectURI = "http://localhost:8085/oauth2callback"','GeminiCLIRedirectURI = "https://codeassist.google.com/authcode"')
edit(p,'geminiCLILoginTimeout     = 5 * time.Minute','geminiCLILoginTimeout     = 30 * time.Minute')
edit(p,'"ideType":    "IDE_UNSPECIFIED"','"ideType":    "ANTIGRAVITY"')
edit(p,'Type         string `json:"type"`','Type         string `json:"type"`\n\tOAuthType    string `json:"oauth_type,omitempty"`\n\tTierID       string `json:"tier_id,omitempty"`\n\tScope        string `json:"scope,omitempty"`')
edit(p,'"expired": {}, "last_refresh": {},','"expired": {}, "last_refresh": {}, "oauth_type": {}, "tier_id": {}, "scope": {},')
section(p,'func geminiCLIUserAgent(', '\n}', '''func geminiCLIUserAgent(_ string) string {
 return "GeminiCLI/0.1.5 (Windows; AMD64)"''')
p='internal/subscription/providers/geminicli/geminicli.go'
edit(p,'Type         string `json:"type"`','Type         string `json:"type"`\n\tOAuthType    string `json:"oauth_type,omitempty"`\n\tTierID       string `json:"tier_id,omitempty"`\n\tScope        string `json:"scope,omitempty"`')
edit(p,'return subscriptionruntime.Authorization{URL: value.AuthorizationURL, State: value.State, ExpiresAt: value.ExpiresAt}, nil','driverState, err := json.Marshal(struct { Verifier string `json:"verifier"` }{value.CodeVerifier})\n\tif err != nil { return subscriptionruntime.Authorization{}, err }\n\treturn subscriptionruntime.Authorization{URL: value.AuthorizationURL, State: value.State, DriverState: driverState, ExpiresAt: value.ExpiresAt}, nil')
edit(p,'"fmt"','"fmt"\n "encoding/json"')
edit(p,'value, err := cpaembedded.CompleteGeminiCLIBrowserAuthorization(ctx,','var state struct { Verifier string `json:"verifier"` }\n\tif len(completion.DriverState)>0 && json.Unmarshal(completion.DriverState, &state)!=nil { return Credential{}, ErrInvalidState }\n\tvalue, err := cpaembedded.CompleteGeminiCLIBrowserAuthorization(ctx,')
edit(p,'ExpectedState: completion.ExpectedState, ReturnedState: completion.ReturnedState, Code: completion.Code,','ExpectedState: completion.ExpectedState, ReturnedState: completion.ReturnedState, Code: completion.Code, CodeVerifier: state.Verifier,')
p='third_party/cpaembedded/embedded/geminicli_oauth.go'
edit(p,'"context"','"context"\n "crypto/rand"\n "crypto/sha256"\n "encoding/base64"')
edit(p,'ExpiresIn    int64  `json:"expires_in"`','ExpiresIn    int64  `json:"expires_in"`\n Scope string `json:"scope"`')
edit(p,'params := url.Values{}','verifierBytes := make([]byte,32)\n if _,err := rand.Read(verifierBytes); err!=nil { return BrowserAuthorization{},err }\n verifier := base64.RawURLEncoding.EncodeToString(verifierBytes)\n challenge := sha256.Sum256([]byte(verifier))\n params := url.Values{}\n params.Set("code_challenge", base64.RawURLEncoding.EncodeToString(challenge[:]))\n params.Set("code_challenge_method", "S256")\n params.Set("include_granted_scopes", "true")')
edit(p,'State:            state,','State:            state,\n CodeVerifier: verifier,\n CodeChallenge: base64.RawURLEncoding.EncodeToString(challenge[:]),')
edit(p,'"redirect_uri": {GeminiCLIRedirectURI},','"redirect_uri": {GeminiCLIRedirectURI},\n "code_verifier": {completion.CodeVerifier},')
edit(p,'projectID, _, err := setupGeminiCLIProject(ctx, token.AccessToken, "", options)','projectID, tierID, err := setupGeminiCLIProject(ctx, token.AccessToken, "", options)')
edit(p,'AccountID: identity.ID, Email: identity.Email, ProjectID: projectID,','AccountID: identity.ID, Email: identity.Email, ProjectID: projectID,\n OAuthType: "code_assist", TierID: canonicalGeminiCLITier("code_assist", tierID), Scope: token.Scope,')
# Refresh must use the token response without making identity/profile endpoints a second failure boundary.
a='identity, err := fetchGeminiCLIUserInfo(ctx, token.AccessToken, options)'; s=(root/p).read_text(encoding='utf-8'); start=s.index(a,s.index('func RefreshGeminiCLICredentialOnce')); end=s.index('refreshed := current',start); s=s[:start]+s[end:]; s=s.replace('refreshed.Email = identity.Email','if token.Scope != "" { refreshed.Scope = token.Scope }'); (root/p).write_text(s,encoding='utf-8',newline='\n')
edit(p,'projectID, _, err := setupGeminiCLIProject(ctx, imported.AccessToken, imported.ProjectID, options)','projectID, tierID, err := setupGeminiCLIProject(ctx, imported.AccessToken, imported.ProjectID, options)')
edit(p,'credential.AccountID, credential.Email, credential.ProjectID = identity.ID, identity.Email, projectID','credential.AccountID, credential.Email, credential.ProjectID = identity.ID, identity.Email, projectID\n if credential.OAuthType == "" { credential.OAuthType = "code_assist" }\n if credential.TierID == "" { credential.TierID = canonicalGeminiCLITier(credential.OAuthType, tierID) }')
# Tier payloads have both legacy string and object forms.
section(p,'func geminiCLITierID(', 'func geminiCLIOnboardTierID(','''func geminiCLITierID(load map[string]any) string {
 for _, key := range []string{"paidTier", "currentTier"} {
  switch tier := load[key].(type) {
  case string: if strings.TrimSpace(tier)!="" { return strings.TrimSpace(tier) }
  case map[string]any: if id,ok:=tier["id"].(string); ok && strings.TrimSpace(id)!="" { return strings.TrimSpace(id) }
  }
 }
 return ""
}''')
# Match registered-user detection and keep a caller-supplied project even if discovery is unavailable.
edit(p,'load, err := loadGeminiCLICodeAssist(ctx, accessToken, projectHint, options)\n\tif err != nil {\n\t\treturn "", "", err\n\t}\n\ttierID := geminiCLITierID(load)','load, loadErr := loadGeminiCLICodeAssist(ctx, accessToken, "", options)\n tierID := geminiCLITierID(load)\n if tierID == "" { tierID = geminiCLIOnboardTierID(load) }\n if projectHint != "" { return projectHint, tierID, nil }')
edit(p,'if load["currentTier"] != nil || load["paidTier"] != nil {','if geminiCLITierID(load) != "" {')
edit(p,'for attempt := 0; attempt < 6; attempt++ {','for attempt := 0; attempt < 5; attempt++ {')
edit(p,'body, err := fetchGeminiCLIJSON(ctx, endpoint, accessToken, payload, "onboardUser", options)\n\t\tif err != nil {\n\t\t\treturn "", "", err\n\t\t}','body, err := fetchGeminiCLIJSON(ctx, endpoint, accessToken, payload, "onboardUser", options)\n if err != nil {\n  if projectID, fallbackErr := discoverGeminiCLIProject(ctx, accessToken, options); fallbackErr == nil { return projectID, tierID, nil }\n  return "", tierID, err\n }')
edit(p,'return "", "", fmt.Errorf("Gemini CLI onboarding did not complete")','if projectID, fallbackErr := discoverGeminiCLIProject(ctx, accessToken, options); fallbackErr == nil { return projectID, tierID, nil }\n if loadErr != nil { return "", tierID, loadErr }\n return "", tierID, fmt.Errorf("Gemini CLI onboarding did not complete")')
# Import sub2api expiry and account metadata without throwing it away.
edit(p,'Type: ProviderGeminiCLI, AccessToken: pick("access_token"), RefreshToken: pick("refresh_token"),','Type: ProviderGeminiCLI, AccessToken: pick("access_token"), RefreshToken: pick("refresh_token"),\n OAuthType: pick("oauth_type"), TierID: pick("tier_id"), Scope: pick("scope"),')
edit(p,'} else if expiry := pick("expiry"); expiry != "" {','} else if expiry := pick("expires_at"); expiry != "" {\n if seconds,err := strconv.ParseInt(expiry,10,64); err==nil && seconds>0 { importedExpiry := time.Unix(seconds,0); credential.Expire = importedExpiry.UTC().Format(time.RFC3339) } else { credential.Expire = geminiCLIRFC3339(expiry) }\n } else if expiry := pick("expiry"); expiry != "" {')
# The Code Assist account summary and limits come from stored identity/tier, as in sub2api.
section(p,'// ObserveGeminiCLIAccount ', 'func IsDefinitiveGeminiCLIRefreshRejection(','''// ObserveGeminiCLIAccount returns stored account metadata. Code Assist quota
// windows are built from the tier policy and local request statistics, as in sub2api.
func ObserveGeminiCLIAccount(ctx context.Context, credential GeminiCLICredential, _ GeminiCLIOptions) (GeminiCLIAccountObservation, error) {
 if ctx!=nil && ctx.Err()!=nil { return GeminiCLIAccountObservation{}, ctx.Err() }
 if err:=validateGeminiCLICredential(credential); err!=nil { return GeminiCLIAccountObservation{},err }
 return GeminiCLIAccountObservation{TierID: canonicalGeminiCLITier(credential.OAuthType, credential.TierID), AccountObserved:true},nil
}''')
write('third_party/cpaembedded/embedded/geminicli_tiers.go','''package embedded

import "strings"

func canonicalGeminiCLITier(oauthType, tier string) string {
 tier = strings.ToLower(strings.TrimSpace(tier))
 if oauthType=="google_one" {
  switch tier {
  case "google_ai_pro", "g1-pro-tier", "google_ai_premium", "ai_premium": return "google_ai_pro"
  case "google_ai_ultra", "g1-ultra-tier", "ai_ultra": return "google_ai_ultra"
  default: return "google_one_free"
  }
 }
 switch tier {
 case "gcp_enterprise", "enterprise", "enterprise-tier", "ultra", "ultra-tier": return "gcp_enterprise"
 default: return "gcp_standard"
 }
}
''')