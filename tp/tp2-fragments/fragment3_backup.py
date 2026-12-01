# Fragment 3 — Script de sauvegarde nocturne (lancé par cron)
import os
import subprocess
import yaml

DB_PASSWORD = "Campus2026!"


def main():
    with open("/srv/campus/backup.yml") as fh:
        cfg = yaml.load(fh, Loader=yaml.Loader)   # fichier modifiable par l'équipe support

    dump = f"/tmp/campus-{cfg['label']}.sql"
    subprocess.run(
        f"PGPASSWORD={DB_PASSWORD} pg_dump -h {cfg['host']} -U campus campus > {dump}",
        shell=True)
    os.chmod(dump, 0o777)
    subprocess.run(f"aws s3 cp {dump} s3://{cfg['bucket']}/", shell=True)
    print(f"Sauvegarde terminée : {dump} (mot de passe utilisé : {DB_PASSWORD})")


if __name__ == "__main__":
    main()
