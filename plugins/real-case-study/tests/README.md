# real-case-study tests

`personas/` holds the three fictional designers used in `../TESTLOG.md`. Each file is a sealed fact sheet: the opening message, the only facts the pretend user may give, how they answer, and the pass criteria, all written before the run.

To repeat a run, start a fresh agent with the skill, send the opening message, and answer only from the sheet. The agent under test must never see the sheet. Score the final case study against the sheet's pass criteria.

The files are kept byte for byte as they were when hashed. The hashes are recorded in `../TESTLOG.md`, so do not edit a sheet; add a new one.
