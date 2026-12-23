# Onboarding: from nothing to a confirmed profile

The aim is to ask the person for very little. They name their profession and point you at their history. You build the profile, they correct it once, then you work on your own.

Onboarding is finished when `python3 scripts/applog.py ready <career-folder>` prints READY. Do not search or apply before that.

## Step 1. Three questions, in one message

1. What is your profession, and what job do you want next? (They may be different.)
2. Where should I keep your career folder, and do you have CVs or certificates to drop in it? Other folders are fine too.
3. How may I read your LinkedIn: from your signed-in browser, from a PDF or data export, or not at all?

Do not offer a fixed list of professions. Take the answer in their own words, then read the matching part of `professions.md`.

Create the workspace:

`python3 scripts/applog.py init <career-folder> --profile <slug> --person "<name>" --profession "<profession>"`

## Step 2. Collect

**LinkedIn, from a signed-in browser.** Never ask for the LinkedIn password, never accept one pasted in chat, and never type one. If the browser is not signed in, open the LinkedIn sign-in page, let the person sign in themselves (including any code), and continue when they say so.

Before the first use, tell them: LinkedIn restricts automated use of accounts, so browsing or applying through an agent carries some risk to the account. The PDF or export route avoids that risk for data gathering. Let them choose, and record the choice in answers.md.

Then open their own profile and read each section in full, using the "Show all" pages: headline, about, experience, education, licences and certifications, skills, projects, languages, volunteering, publications, recommendations received. Read only. Do not edit the profile, message anyone, or open their inbox or connections.

**LinkedIn, without a browser.** Either file goes in `inputs/`:
- On their own profile page, use the option to save the profile as a PDF.
- In settings, under data privacy, request a copy of their data. It arrives later as a set of CSV files, and is more complete than the PDF. Read only the career files (profile, positions, education, skills, certifications, projects, languages). Skip messages, connections and contacts.

**Files.** Read `inputs/` and any other folder they named. Record extra folders in answers.md so later sessions check them too.

**Nothing available?** Interview them instead: current job, what they did there, results they are proud of, then each earlier job. Ten minutes of answers is enough for a first draft.

## Step 3. Draft everything yourself

Write master.md following `01-master-profile.md`, and prefill answers.md with everything the sources already show. Do not send the person an empty form. Mark each guess as a guess.

## Step 4. One review message

Send one message containing:
1. A short summary of the profile: roles with dates, top skills with years, licences, strongest achievements.
2. Conflicts and gaps, as numbered questions. Include only what blocks applications: missing dates, licence status, countries, sponsorship, notice period, salary floor, contact email and phone.
3. The autonomy choice, stated plainly: "Once you confirm, I will find and submit matching applications without asking each time. Outreach messages still wait for your approval. Say 'review first' or 'prepare only' if you prefer that."

When they confirm, apply their corrections, set the first lines of master.md to `Status: CONFIRMED by candidate on YYYY-MM-DD`, record their autonomy choice, and run `ready`. Silence is not confirmation. Never set that line yourself without their answer.

## After onboarding

Run Phases 3 to 8 without checking in, within the autonomy they chose. Collect questions as handoffs and report them together at the end of a batch. Come back early only for an interview or a deadline, or when a fact in master.md turns out to be wrong.
