import base64, pathlib
here = pathlib.Path(__file__).parent
html = (here/'template.html').read_text().replace('__CITIES__', base64.b64encode((here/'cities.glb').read_bytes()).decode()).replace('__GLB__', base64.b64encode((here/'scene.glb').read_bytes()).decode())
(here.parent/'index.html').write_text(html)
