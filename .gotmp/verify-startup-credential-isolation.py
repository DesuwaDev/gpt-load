from pathlib import Path
p=Path('internal/state/loader/channel_loader_test.go');s=p.read_text(encoding='utf-8');a=s.index('func TestValidatedLoaderRejectsWrongEncryptionKeyBeforePublishing');b=s.index('func testSubscriptionRuntime',a)
s=s[:a]+'''func TestValidatedLoaderQuarantinesInvalidCredentialsBeforePublishing(t *testing.T) {
 t.Parallel()
 for _, test := range []struct { name, canonical, errorCode string; wrongKey, wrongFingerprint bool }{
  {name:"wrong encryption key", canonical:`{"api_key":"startup-secret"}`, errorCode:models.CredentialStartupDecryptFailed, wrongKey:true},
  {name:"invalid stored shape", canonical:`{"token":"must-not-leak"}`, errorCode:models.CredentialStartupShapeInvalid},
  {name:"fingerprint mismatch", canonical:`{"api_key":"startup-secret"}`, errorCode:models.CredentialStartupFingerprintMismatch, wrongFingerprint:true},
 } {
  t.Run(test.name, func(t *testing.T) {
   db := openMigratedDatabase(t)
   group := models.Group{Name:"validated-startup", ChannelID:string(channel.OpenAI), Params:models.JSON(`{}`), Models:models.JSON(`[]`), Overrides:models.JSON(`{}`), Enabled:true}
   mustCreate(t,db,&group)
   crypto,err:=encryption.NewService("correct-master-key"); if err!=nil { t.Fatal(err) }
   ciphertext,err:=crypto.Encrypt(test.canonical); if err!=nil { t.Fatal(err) }
   fingerprint:=crypto.Hash(test.canonical); if test.wrongFingerprint { fingerprint=crypto.Hash("different credential") }
   row:=models.Credential{GroupID:group.ID, Data:ciphertext, Fingerprint:fingerprint, Status:models.CredentialStatusActive}
   mustCreate(t,db,&row)
   validator:=crypto
   if test.wrongKey { validator,err=encryption.NewService("wrong-master-key");if err!=nil{t.Fatal(err)} }
   manager:=state.NewManager();registry:=state.NewCredentialRegistry();channels,subscriptions:=testSubscriptionRuntime(t)
   if err:=loader.NewWithCredentialValidation(db,manager,registry,channels,subscriptions,validator).Load(t.Context());err!=nil { t.Fatal(err) }
   if manager.Current()==nil || len(registry.Snapshot())!=1 { t.Fatal("quarantined credential must remain visible while configuration starts") }
   if candidates:=registry.CollectCredentialCandidates([]uint{group.ID},nil,time.Now());len(candidates)!=0 { t.Fatal("an unvalidated credential became schedulable") }
   var saved models.Credential; if err:=db.First(&saved,row.ID).Error;err!=nil { t.Fatal(err) }
   if !saved.StartupQuarantined() || saved.AuthErrorCode!=test.errorCode || saved.Data!=row.Data || saved.Fingerprint!=row.Fingerprint || saved.SecretVersion!=row.SecretVersion { t.Fatal("startup quarantine rewrote a secret or failed to persist its auth gate") }
   // A second load must preserve the same gate rather than crash or re-enable it.
   if err:=loader.NewWithCredentialValidation(db,manager,registry,channels,subscriptions,validator).Load(t.Context());err!=nil { t.Fatal(err) }
   if candidates:=registry.CollectCredentialCandidates([]uint{group.ID},nil,time.Now());len(candidates)!=0 { t.Fatal("restart re-enabled quarantined credentials") }
  })
 }
}

func TestValidatedLoaderKeepsHealthyCredentialsWhenOneFingerprintIsInvalid(t *testing.T) {
 t.Parallel()
 db:=openMigratedDatabase(t)
 group:=models.Group{Name:"mixed-startup",ChannelID:string(channel.OpenAI),Params:models.JSON(`{}`),Models:models.JSON(`[]`),Overrides:models.JSON(`{}`),Enabled:true}
 mustCreate(t,db,&group)
 crypto,err:=encryption.NewService("mixed-startup-master-key");if err!=nil{t.Fatal(err)}
 rows:=make([]models.Credential,2)
 for index,raw:=range []string{`{"api_key":"healthy"}`,`{"api_key":"damaged"}`} {
  ciphertext,err:=crypto.Encrypt(raw);if err!=nil{t.Fatal(err)}
  fingerprint:=crypto.Hash(raw);if index==1 {fingerprint=crypto.Hash("mismatched")}
  rows[index]=models.Credential{GroupID:group.ID,Data:ciphertext,Fingerprint:fingerprint,Status:models.CredentialStatusActive}
  mustCreate(t,db,&rows[index])
 }
 registry:=state.NewCredentialRegistry();channels,subscriptions:=testSubscriptionRuntime(t)
 if err:=loader.NewWithCredentialValidation(db,state.NewManager(),registry,channels,subscriptions,crypto).Load(t.Context());err!=nil{t.Fatal(err)}
 candidates:=registry.CollectCredentialCandidates([]uint{group.ID},nil,time.Now())
 if len(candidates)!=1 || candidates[0].ID!=rows[0].ID {t.Fatal("one damaged credential prevented the healthy credential from being selected")}
 var healthy models.Credential;if err:=db.First(&healthy,rows[0].ID).Error;err!=nil{t.Fatal(err)}
 if healthy.AuthState!=models.CredentialAuthStateReady||healthy.AuthErrorCode!=""{t.Fatal("healthy credential was modified")}
}

'''+s[b:];p.write_text(s,encoding='utf-8',newline='\n')
p=Path('internal/state/loader/subscription_identity_test.go');s=p.read_text(encoding='utf-8');anchor='\t\t{channel.GeminiCLI, `';a=s.index(anchor);b=s.index('\n',a);s=s[:b]+'''\n        // A historical serializer can write optional fields in a different order.
        {channel.GeminiCLI, `{"type":"gemini_cli","access_token":"access","refresh_token":"refresh","account_id":"account","email":"fixture@example.test","project_id":"project","expired":"2099-01-01T00:00:00Z","oauth_type":"code_assist","tier_id":"gcp_standard"}`, "account"},'''+s[b:];p.write_text(s,encoding='utf-8',newline='\n')