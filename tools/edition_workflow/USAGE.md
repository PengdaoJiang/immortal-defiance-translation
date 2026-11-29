# Default reading

Run `python -I -S -B tools/edition_workflow/entry.py --chapter SU-000216`.
State and authority are explicitly pinned by deployment configuration.
No new acceptance or publishing is performed by this command.
Export exact version members with --english, --bilingual, or --manifest.
Use --expected-token to require one activation and --output for exclusive file creation.
The native manifest describes the selected workflow version, not a rewritten historical receipt.
For three separate master exports, reuse the same --expected-token on every command.
The first command reports its token on stderr; later commands must use that token.
A version change is rejected rather than silently mixing members. Each invocation holds one version.
Separate CLI commands are NOT a multi-file atomic transaction.
