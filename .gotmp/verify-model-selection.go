package main

import (
  "bytes"
  "context"
  "database/sql"
  "encoding/json"
  "fmt"
  "net/http"
  "os"
  "time"
  _ "github.com/glebarez/go-sqlite"
)

func main() {
  ctx, cancel := context.WithTimeout(context.Background(), 25*time.Second)
  defer cancel()
  db, err := sql.Open("sqlite", "file:/app/data/gpt-load.db?mode=ro")
  if err != nil { panic("open application database failed") }
  defer db.Close()
  var stageID string
  err = db.QueryRowContext(ctx, `SELECT id FROM credential_stages WHERE channel_id = 'gemini_cli' AND status = 'ready' AND expires_at_ms > ? ORDER BY created_at_ms DESC LIMIT 1`, time.Now().UnixMilli()).Scan(&stageID)
  if err == sql.ErrNoRows { fmt.Println("No unexpired ready Gemini CLI draft credential; operator retry is required."); return }
  if err != nil { panic("query draft metadata failed") }
  payload, _ := json.Marshal(map[string]any{"channel_id":"gemini_cli", "connection_type":"subscription", "params":map[string]any{}, "staged_credential_id":stageID})
  req, _ := http.NewRequestWithContext(ctx, http.MethodPost, "http://127.0.0.1:3001/api/models/discover", bytes.NewReader(payload))
  req.Header.Set("Authorization", "Bearer "+os.Getenv("AUTH_KEY"))
  req.Header.Set("Content-Type", "application/json")
  response, err := (&http.Client{}).Do(req)
  if err != nil { panic("local model-selection request failed") }
  defer response.Body.Close()
  fmt.Printf("Model selection HTTP %d\n", response.StatusCode)
  var result struct { Code any `json:"code"`; Data struct { Models []struct { ID string `json:"id"`; Sources []string `json:"sources"` } `json:"models"` } `json:"data"` }
  if err := json.NewDecoder(response.Body).Decode(&result); err != nil { panic("invalid control response") }
  fmt.Printf("Models: %d; code: %v\n", len(result.Data.Models), result.Code)
  for _, model := range result.Data.Models { fmt.Printf("%s %v\n", model.ID, model.Sources) }
  if response.StatusCode != http.StatusOK || len(result.Data.Models) != 17 { os.Exit(1) }
}
