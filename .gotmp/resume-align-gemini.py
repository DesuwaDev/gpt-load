from pathlib import Path
source=Path('E:/ai/gpt-load/.gotmp/align-gemini.py').read_text(encoding='utf-8')
exec(source[:source.index("p='third_party/cpaembedded/embedded/geminicli.go'")]+"p='third_party/cpaembedded/embedded/geminicli_oauth.go'\n"+source[source.index("a='identity, err := fetchGeminiCLIUserInfo"):])