# A page beside the chat

Only when they ask for it. Before you make it, say in one sentence that a private page will be made in their Claude account, and wait for a yes.

Shows the brand book filling up live and lets the member correct it.
The page is `$SKILL/assets/editor.html`. It must be the member's OWN artifact: saving, voice and the connector do not work through somebody else's shared link.

- **Find it**: `list_artifacts` with query "Istok Studio editor". Use the member's own. Never make a second one, their brands are saved in the first.
- **None yet**: `publish_files` with title "Istok Studio editor", icon "microphone", that file as `index.html`. Then `declare_capabilities` with exactly:
  ```json
  {"sample":{"webSearch":true},"tts":{},"dictation":{},"speech":{},"db":{"rules":[{"path":"","read":"owner","write":"owner"}]},"user":{},"downloads":true,"mcp":{"servers":[{"server":"Istok Studio","tools":["list_brands","create_brand","update_brand","set_rules"]}]}}
  ```
- **The document**: `db_whoami` gives the member's id; the path is `data/users/<id>/<brand-slug>`. `db_get` first, then `db_write` with `ifVersion` (`set` only when it does not exist, else `merge` the changed fields; lists such as `got`, `kr` and `plan` are always sent whole).
  ```json
  {"id":"<brand-slug>","chat":true,"ime":"","src":"site","profil":"","pitanje":"the question you are asking now",
   "got":[{"v":"cinjenica","n":"","t":""},{"v":"prica","n":"title","t":""},{"v":"recenica","n":"","t":""},{"v":"pravilo","n":"","t":""},{"v":"video","n":"title","t":"first sentence"}],
   "kr":[{"p":"question","o":"answer, word for word"}],
   "plan":[{"nalaz":"what you found","izvor":"page, review, or \"posao\" for a step of the job","pitanje":"the question","stanje":"ceka | pitano | preskoceno"}],
   "objave":null,"studio":null,"t":0}
  ```
  `id` equals the last part of the path. `objave` at the end: `[{"naslov":"up to 5 words","opis":"2 to 5 short sentences"}]`, three of them. `studio`: `{"gotov":true,"id":"<brand id>","ime":"<name>"}` once the brand is in Istok Studio, so the page does not offer to save it twice. `t` is the time in milliseconds.
- **No artifact tools here**: do the interview anyway, and after every fifth answer show the brand so far in the chat.
- The page can also interview by itself in Chrome. It then uses the member's own Claude and asks them for permission first; the answers land in the same place.
- **A newer `editor.html`**: publish it to the same artifact (slug and `base_version`), so saved brands stay.
