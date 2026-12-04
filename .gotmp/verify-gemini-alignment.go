package main

import (
 "bytes"
 "context"
 "encoding/json"
 "fmt"
 "net/http"
 "os"
 "time"
)

type observation struct {
 State string `json:"state"`
 LastError string `json:"last_error_code"`
 Snapshot *struct {
  Plan struct { Name string `json:"name"` } `json:"plan_summary"`
  Windows []struct { ID string `json:"id"`; Label string `json:"label"`; Used *float64 `json:"used"`; Limit *float64 `json:"limit"`; State string `json:"state"` } `json:"quota_windows"`
 } `json:"snapshot"`
}
func main() {
 ctx,cancel:=context.WithTimeout(context.Background(),55*time.Second); defer cancel()
 for _,method:=range []string{http.MethodPost,http.MethodGet} {
  target:="http://127.0.0.1:3001/api/groups/6/credentials/21"
  if method==http.MethodPost { target+="/observation-refresh" }
  req,_:=http.NewRequestWithContext(ctx,method,target,bytes.NewBufferString(`{}`))
  req.Header.Set("Authorization","Bearer "+os.Getenv("AUTH_KEY"));req.Header.Set("Content-Type","application/json")
  resp,err:=http.DefaultClient.Do(req);if err!=nil {fmt.Println("Local observation request failed");os.Exit(1)}
  var result struct { Code any `json:"code"`; Data json.RawMessage `json:"data"` }
  err=json.NewDecoder(resp.Body).Decode(&result);resp.Body.Close()
  fmt.Printf("%s credential observation HTTP %d\n",method,resp.StatusCode)
  if err!=nil||resp.StatusCode!=200 {fmt.Println("Unexpected control response");os.Exit(1)}
  var value observation
  if method==http.MethodGet {var detail struct{Observation observation `json:"observation"`};err=json.Unmarshal(result.Data,&detail);value=detail.Observation}else{err=json.Unmarshal(result.Data,&value)}
  if err!=nil||value.Snapshot==nil {fmt.Println("Missing observation snapshot");os.Exit(1)}
  fmt.Printf("state=%s; last_error=%s; plan=%s; windows=%d\n",value.State,value.LastError,value.Snapshot.Plan.Name,len(value.Snapshot.Windows))
  for _,window:=range value.Snapshot.Windows {
   used,limit:="unknown","unknown";if window.Used!=nil {used=fmt.Sprint(*window.Used)};if window.Limit!=nil{limit=fmt.Sprint(*window.Limit)}
   fmt.Printf("%s %s used=%s limit=%s state=%s\n",window.ID,window.Label,used,limit,window.State)
  }
  if value.LastError!=""||len(value.Snapshot.Windows)!=2 {os.Exit(1)}
 }
}