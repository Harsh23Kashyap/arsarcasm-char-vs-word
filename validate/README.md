# validate

`validate_primary.py`: independent validator written from PROTOCOL.md and the CSVs only; it imports nothing from src/ or scripts/. It refits both arms, recomputes every number in results/evaluation/primary.json and results/evaluation-amend1/discordant.json (43 checks), and rejects 8 planted corruptions. Saved record: results/primary-validation.json. Set VALIDATION_OUT to write a new record instead.
