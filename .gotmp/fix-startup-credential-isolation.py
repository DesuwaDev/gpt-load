from pathlib import Path

def read(path): return Path(path).read_text(encoding='utf-8')
def write(path,s): Path(path).write_text(s,encoding='utf-8',newline='\n')
def edit(path,old,new):
 s=read(path);assert old in s,(path,old[:60]);write(path,s.replace(old,new,1))

p='third_party/cpaembedded/embedded/geminicli.go'
edit(p,'''if credential.OAuthType == "" {
		credential.OAuthType = "code_assist"
	}
	credential.TierID = canonicalGeminiCLITier(credential.OAuthType, credential.TierID)''','''// Reading old persisted credentials must not add fields and change their fingerprint.
 if credential.TierID != "" {
  credential.TierID = canonicalGeminiCLITier(credential.OAuthType, credential.TierID)
 }''')
p='internal/storage/models/group.go'
s=read(p);idx=s.index('type CredentialAuthState string');s=s[:idx]+'''// These bounded codes mark credentials rejected locally during startup.
const (
 CredentialStartupDecryptFailed = "startup_decrypt_failed"
 CredentialStartupShapeInvalid = "startup_shape_invalid"
 CredentialStartupFingerprintMismatch = "startup_fingerprint_mismatch"
)

func (credential Credential) StartupQuarantined() bool {
 if credential.AuthState != CredentialAuthStateReauthorizationRequired { return false }
 switch credential.AuthErrorCode {
 case CredentialStartupDecryptFailed, CredentialStartupShapeInvalid, CredentialStartupFingerprintMismatch:
  return true
 default: return false
 }
}

'''+s[idx:];write(p,s)
p='internal/state/loader/loader.go'
s=read(p);a=s.index('func (l *Loader) validatePersistedCredentials(');b=s.index('func queryCompileRows(',a);s=s[:a]+s[b:];s=s.replace('\n\t"crypto/subtle"','').replace('l.validatePersistedCredentials(input, entries)','l.validatePersistedCredentials(ctx, input, entries)',1);write(p,s)
write('internal/state/loader/credential_validation.go','''package loader

import (
 "context"
 "crypto/subtle"
 "fmt"
 "strings"
 "time"

 "gpt-load/internal/channel"
 "gpt-load/internal/state"
 "gpt-load/internal/storage/models"

 "github.com/sirupsen/logrus"
 "gorm.io/gorm"
)

type credentialValidationIssue struct { index int; code string }

// Credential data failures are isolated to that row. Missing execution bindings
// remain configuration errors; no unvalidated credential becomes schedulable.
func (l *Loader) validatePersistedCredentials(ctx context.Context, input state.CompileInput, entries []state.CredentialEntry) error {
 if l.encryption == nil { return nil }
 type validationTarget struct { channelID channel.ID; connectionType string }
 targets := make(map[uint]validationTarget, len(input.Groups))
 for _, group := range input.Groups { targets[group.ID] = validationTarget{group.ChannelID, group.ConnectionType} }
 issues := []credentialValidationIssue{}
 for index, entry := range entries {
  target, exists := targets[entry.GroupID]
  if !exists { return fmt.Errorf("validate credential %d for group %d: execution target is missing", entry.ID, entry.GroupID) }
  expectedConnection, known := l.channelRegistry.ConnectionType(target.channelID)
  if !known || strings.TrimSpace(target.connectionType) != expectedConnection {
   return fmt.Errorf("validate credential %d for group %d: connection does not match channel", entry.ID, entry.GroupID)
  }
  if expectedConnection != string(models.ConnectionTypeAPIKey) && (expectedConnection != string(models.ConnectionTypeSubscription) || l.subscriptions == nil) {
   return fmt.Errorf("validate credential %d for group %d: subscription driver is unavailable", entry.ID, entry.GroupID)
  }
  plaintext, err := l.encryption.Decrypt(entry.EncryptedValue)
  if err != nil { issues = append(issues, credentialValidationIssue{index, models.CredentialStartupDecryptFailed}); continue }
  // The persisted HMAC describes the bytes originally encrypted, not the JSON
  // a newer serializer might produce after adding optional provider defaults.
  storedFingerprint := l.encryption.Hash(plaintext)
  raw := []byte(plaintext); plaintext = ""
  var canonical []byte
  if expectedConnection == string(models.ConnectionTypeSubscription) {
   canonical, err = l.subscriptions.CanonicalCredential(target.channelID, raw)
  } else {
   credential, validateErr := l.channelRegistry.ValidateCredential(target.channelID, raw)
   err = validateErr
   if err == nil { canonical = credential.CanonicalJSON() }
  }
  clear(raw)
  if err != nil { clear(canonical); issues = append(issues, credentialValidationIssue{index, models.CredentialStartupShapeInvalid}); continue }
  canonicalFingerprint := l.encryption.Hash(string(canonical)); clear(canonical)
  storedMatches := subtle.ConstantTimeCompare([]byte(storedFingerprint), []byte(entry.Fingerprint))
  canonicalMatches := subtle.ConstantTimeCompare([]byte(canonicalFingerprint), []byte(entry.Fingerprint))
  if storedMatches | canonicalMatches != 1 { issues = append(issues, credentialValidationIssue{index, models.CredentialStartupFingerprintMismatch}) }
 }
 if len(issues) == 0 { return nil }
 // Keep encrypted data, fingerprints, identity and secret versions intact.
 // A durable auth gate keeps later registry reloads from re-enabling bad rows.
 if err := l.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
  for _, issue := range issues {
   entry := entries[issue.index]
   result := tx.Model(&models.Credential{}).
    Where("id = ? AND group_id = ? AND secret_version = ? AND fingerprint = ?", entry.ID, entry.GroupID, entry.Version, entry.Fingerprint).
    Updates(map[string]any{"auth_state": models.CredentialAuthStateReauthorizationRequired, "auth_error_code": issue.code, "updated_at_ms": time.Now().UnixMilli()})
   if result.Error != nil { return fmt.Errorf("quarantine credential %d: update failed", entry.ID) }
   if result.RowsAffected != 1 { return fmt.Errorf("quarantine credential %d: stored version changed", entry.ID) }
  }
  return nil
 }); err != nil { return err }
 for _, issue := range issues {
  entry := &entries[issue.index]
  entry.AuthState = state.CredentialAuthStateReauthorizationRequired
  logrus.WithFields(logrus.Fields{"event":"startup.credential_quarantined", "credential_id":entry.ID, "group_id":entry.GroupID, "error_code":issue.code}).Warn("credential failed startup validation and requires repair")
 }
 return nil
}
''')
# Display quarantined rows without decrypting or parsing them again.
p='internal/control/credentials.go'
edit(p,') (string, CredentialAccountResponse, error) {\n\tif normalizeGroupConnectionType', ''') (string, CredentialAccountResponse, error) {
 if row.StartupQuarantined() { return fmt.Sprintf("Credential #%d", row.ID), CredentialAccountResponse{}, nil }
 if normalizeGroupConnectionType''')
idx=read(p).index('func (s *Service) mapCredentialCollection(');s=read(p);s=s[:idx]+'''// Presentation still lists quarantined rows so an operator can reconnect or
// replace them. Secret-reveal and mutation paths retain normal validation.
func (s *Service) decodeCredentialForDisplay(group models.Group, row models.Credential) (json.RawMessage, string, error) {
 if row.StartupQuarantined() { return nil, "", nil }
 return s.decodeCredential(group, row)
}

'''+s[idx:];write(p,s)
edit(p,'s.decodeCredential(observation.group, row)','s.decodeCredentialForDisplay(observation.group, row)')
edit(p,'query.modern != nil && query.modern.credentialKey != "" {','query.modern != nil && query.modern.credentialKey != "" && !row.StartupQuarantined() {')
for p,old in [
 ('internal/control/home_subscription_accounts.go','s.decodeCredential(group, representative.credential)'),
 ('internal/control/credential_mutations.go','s.decodeCredential(group, row)'),
 ('internal/control/credential_observations.go','s.decodeCredential(group, credential)'),
 ('internal/control/modern_credential_options.go','s.decodeCredential(*row.Group, row)')]:
 # In mutation file target only the display mapping, not secret mutations.
 if p.endswith('credential_mutations.go'):
  s=read(p);a=s.index('func (s *Service) mapCredentialItem(');s=s[:a]+s[a:].replace(old,old.replace('decodeCredential','decodeCredentialForDisplay'),1);write(p,s)
 else: edit(p,old,old.replace('decodeCredential','decodeCredentialForDisplay'))
p='internal/control/modern_credential_options.go'
edit(p,'\t\tif row.Group == nil || row.IdentityFingerprint == "" {','\t\tif row.StartupQuarantined() { continue }\n\t\tif row.Group == nil || row.IdentityFingerprint == "" {')
p='internal/control/credential_mutations.go'
edit(p,'\titem.AuthState = string(row.AuthState)\n\titem.Mark,','\titem.AuthState = string(row.AuthState)\n item.AuthErrorCode = safeInternalErrorCode(row.AuthErrorCode)\n\titem.Mark,')