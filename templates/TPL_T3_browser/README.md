# TPL_T3_browser

A one-file Three.js viewer for a `.glb`.

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Open <http://127.0.0.1:8000/>. To show another model, replace `assets/SM_ContentOps_Test.glb` or add
`?model=assets/YourModel.glb` to the address. Opening `index.html` directly does not work: browsers
block modules and model files on `file://`.
