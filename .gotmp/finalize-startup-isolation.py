from pathlib import Path

def edit(path,old,new):
 p=Path(path);s=p.read_text(encoding='utf-8');assert old in s,(path,old[:55]);p.write_text(s.replace(old,new,1),encoding='utf-8',newline='\n')
p='internal/state/loader/credential_validation.go'
edit(p,'''if result.RowsAffected != 1 {
				return fmt.Errorf("quarantine credential %d: stored version changed", entry.ID)
			}''','''if result.RowsAffected != 1 {
    // MySQL may report zero changed rows for an already quarantined record.
    var unchanged int64
    err := tx.Model(&models.Credential{}).
     Where("id = ? AND group_id = ? AND secret_version = ? AND fingerprint = ? AND auth_state = ? AND auth_error_code = ?", entry.ID, entry.GroupID, entry.Version, entry.Fingerprint, models.CredentialAuthStateReauthorizationRequired, issue.code).
     Count(&unchanged).Error
    if err != nil || unchanged != 1 { return fmt.Errorf("quarantine credential %d: stored version changed", entry.ID) }
   }''')
p='web/src/frontends/classic/features/groups/credentials/SubscriptionAccountCard.vue'
edit(p,'const authErrorKeys: Readonly<Record<string, string>> = {','''const authErrorKeys: Readonly<Record<string, string>> = {
  startup_decrypt_failed: 'group.credentials.subscription.authError.storedInvalid',
  startup_shape_invalid: 'group.credentials.subscription.authError.storedInvalid',
  startup_fingerprint_mismatch: 'group.credentials.subscription.authError.storedInvalid',''')
for locale,message in [
 ('zh-CN','此凭据未通过本地完整性校验，已隔离，不影响其他账号。请重新连接或导入有效凭据；原有记录已保留。'),
 ('en-US','This credential failed local validation and was isolated. Other accounts remain available. Reconnect or import a valid credential; the stored record is retained.'),
 ('ja-JP','この認証情報はローカル検証に失敗したため隔離されています。他のアカウントには影響しません。再接続するか、有効な認証情報をインポートしてください。保存済みレコードは保持されています。')]:
 edit(f'web/src/frontends/classic/i18n/locales/{locale}/group.ts','        authError: {',f"        authError: {{\n          storedInvalid: '{message}',")
p=Path('internal/control/credential_startup_quarantine_test.go');p.write_text('''package control

import (
 "encoding/json"
 "fmt"
 "strings"
 "testing"

 "gpt-load/internal/storage/models"
)

func TestQuarantinedCredentialRemainsManageableWithoutParsingItsSecret(t *testing.T) {
 t.Parallel()
 fixture,groupID,credentialID:=newSubscriptionCredentialFixture(t)
 damaged,err:=fixture.encryption.Encrypt(`{"type":"codex","access_token":"must-not-leak-damaged-secret"}`)
 if err!=nil{t.Fatal(err)}
 if err:=fixture.db.Model(&models.Credential{}).Where("id = ?",credentialID).Update("data",damaged).Error;err!=nil{t.Fatal(err)}
 markStoredCredentialAuthState(t,fixture,credentialID,models.CredentialAuthStateReauthorizationRequired,models.CredentialStartupShapeInvalid)
 collection,err:=fixture.service.ListGroupCredentials(t.Context(),groupID,CredentialCollectionQuery{Page:1,PageSize:20})
 if err!=nil{t.Fatal(err)}
 if len(collection.Items)!=1||collection.Items[0].Mask!=fmt.Sprintf("Credential #%d",credentialID)||collection.Items[0].AuthErrorCode!=models.CredentialStartupShapeInvalid {t.Fatal("quarantined credential was not listed with a safe repair state")}
 detail,err:=fixture.service.GetCredentialDetail(t.Context(),groupID,credentialID)
 if err!=nil{t.Fatal(err)}
 if detail.Credential.AuthErrorCode!=models.CredentialStartupShapeInvalid {t.Fatal("credential details omitted the repair reason")}
 options,err:=fixture.service.ListModernCredentialOptions(t.Context())
 if err!=nil||len(options)!=0{t.Fatal("identity selector tried to parse or select an invalid credential")}
 raw,err:=json.Marshal(detail);if err!=nil{t.Fatal(err)}
 if strings.Contains(string(raw),"must-not-leak")||strings.Contains(string(raw),damaged){t.Fatal("quarantined credential presentation exposed secret data")}
}
''',encoding='utf-8',newline='\n')
p=Path('docs/channels/gemini-cli.md');s=p.read_text(encoding='utf-8');s+='''
## 升级与异常凭据

启动校验同时支持保存时原始 JSON 的 HMAC 和已校验规范 JSON 的 HMAC。旧 Gemini CLI 凭据缺少新增的可选字段时，不会在读取过程中补写默认字段，也不会因新版 JSON 字段顺序变化而误报指纹错误；加密内容、指纹与身份无需重写。

真正解密失败、格式无效或两种表示都无法匹配指纹的凭据，会保留原记录并持久标记为需要修复，退出可调度池。启动仍发布其管理信息及其他健康凭据；账号列表和详情用安全占位信息展示异常记录，不再解析或泄漏坏凭据。可重新连接或导入有效凭据，仍可解析的订阅凭据也可显式尝试刷新恢复。此隔离针对凭据正文错误，不会忽略数据库、分组绑定或全局配置错误。
''';p.write_text(s,encoding='utf-8',newline='\n')