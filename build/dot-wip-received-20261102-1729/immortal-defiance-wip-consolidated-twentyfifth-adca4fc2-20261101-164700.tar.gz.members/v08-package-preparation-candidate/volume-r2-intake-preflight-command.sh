# Read-only by default: no --execute. Root rechecks and allocates the still-unused ID before actual reception.
python -B [historical staging path omitted] \
  --repo . \
  --producer-task-id /root/complete_su219_221_drafts \
  --input-manifest-path data/editorial/m5/local-20261030/v08-1067-1074/volume-input-manifest-r2.json \
  --input-sha256 70B1814BBC29F55144942AE29BDF43E2B110BB198A194E60987AE93A13AA0559 \
  --dossier-path data/editorial/m5/local-20261030/v08-1067-1074/volume-producer-dossier.md \
  --dossier-sha256 C64A9DF5D8BA7786E7757AD3B00B233BF4239C10EF3627E5A99727F99C9C02E6 \
  --confirmed-at 2026-10-30T12:30:23Z \
  --receipt-id RCP-20261030-0001
