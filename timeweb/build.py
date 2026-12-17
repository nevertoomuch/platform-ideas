from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

source = Path(__file__).resolve().parent
project = source.parent
archive = project / "timeweb-ideas.zip"
with ZipFile(archive, "w", ZIP_DEFLATED) as out:
    for name in ("install.py", "requirements.txt"):
        out.write(source / name, "ideas/" + name)
    for name in (".htaccess", "wsgi.py"):
        out.write(source / name, "ideas/public_html/" + name)
    for name in ("index.html", "style.css", "app.js", "campus.svg"):
        out.write(project / "frontend" / name, "ideas/public_html/" + name)
    out.write(project / "backend/manage.py", "ideas/backend/manage.py")
    for package in ("config", "appeals"):
        for path in sorted((project / "backend" / package).rglob("*.py")):
            out.write(path, "ideas/" + path.relative_to(project).as_posix())
print(archive)
