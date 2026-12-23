# Multiple profiles and Google Drive sync

## One profile or several?

| Situation | Do this |
|---|---|
| One person, related roles (account executive and account manager) | One profile. Add a positioning angle and a CV variant. |
| One person, different careers (sales and teaching) | One profile per career, with the same `--person` name. |
| Different people (partner, friend, client) | One profile per person. |

```
<career-folder>/
└── profiles/
    ├── sales/        profile.json, inputs/, master.md, answers.md, cvs/, applications/
    └── marketing/    same structure, fully separate
```

Commands:
- Create: `python3 scripts/applog.py init <career-folder> --profile marketing --person "<name>" --profession "Marketing"`
- List: `python3 scripts/applog.py profiles <career-folder>`
- Use: add `--profile marketing` to `ready`, `check`, `add`, `status` and `stats`.

Rules:
- State which profile you are using at the start of a session. If several exist and the request does not make it clear, ask.
- Never move facts between different people. Between profiles of one person, copy shared facts (contact details, work history, education, languages) when creating the second profile, and update both when one changes. The history stays the same in every profile. Only the emphasis differs.
- The duplicate check covers all profiles that share the same person name. One employer should not receive two conflicting applications from one person.
- An older workspace with master.md directly in the career folder keeps working as a single profile. To add a second one, ask first, then move the existing files into `profiles/<slug>/` and run `init` for that slug, which adds what is missing without overwriting.

## Google Drive sync (optional, off by default)

Offer it once during onboarding. These files hold contact details, salary expectations and work history, so set it up only when the person says yes.

**Option A: a synced folder (recommended).** With Google Drive for desktop installed, put the career folder inside their Drive folder. Google keeps every device up to date and there is nothing else to run. To move an existing career folder, copy it, check the copy with `ready` and `profiles`, then let the person remove the old one.

**Option B: a Drive connector.** Use it when Drive tools are available but the desktop app is not.
- Create one private folder with the same structure, and record its name and link in answers.md.
- Upload at the end of each session: master.md, answers.md, new CVs, the application log and action items.
- At the start of each session, compare the Drive copies with the local ones. If only one side changed, take that one. If both changed, show the differences and ask. Never overwrite silently.
- Some connectors can only change files they created. If an update is refused, say so and leave the file as it is.

Under both options:
- Never share the folder or change its permissions, and never delete anything in Drive.
- Leave out ID documents, passports, bank details and passwords.
- If master.md was edited in Drive, summarise what changed, and treat facts the person added as confirmed by them.
- Files named "(1)" or "conflicted copy" mean two devices edited at once. Compare them and ask which to keep. For the application log, keep the rows from both.

**Career material in several folders.** The person can name any number of local or Drive folders to read from. List them under "Extra folders" in answers.md, check them for new files at the start of a session, and never move or change the files there.
