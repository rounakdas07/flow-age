# 13 of 40 flow diversion studies set an upper age below 80

Prepared for adsilico by Rounak Das, 16 December 2026

23 studies give an upper age in years. Of those, 13 set it at 75 and 10 at 80. A further 17 give no upper limit in the structured field. The table identifies where a virtual population team would need additional evidence about older adults.

## Data and checks

Pulled on 16 December 2026.

- [ClinicalTrials.gov structured records](https://clinicaltrials.gov/api/v2/studies?query.term=%22flow+diverter%22+OR+%22flow+diversion%22+OR+%22flow-diverting%22+OR+%22pipeline+embolization%22&countTotal=true&pageSize=1000&fields=NCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Intracranial+Aneurysm)

The search covered intracranial aneurysm records. Conditions had to name an aneurysm and a cerebral, intracranial, brain, carotid or neurovascular term. The title had to name flow diversion, a flow diverter or a Pipeline embolisation or Flex device. This avoids counting a comparator mentioned only in an intervention list. Withdrawn studies and missing or zero enrolment were excluded.

Lower stated maximum age first, unstated limits last. Ties favour actual counts, then larger studies and trial ID.

These are protocol limits. They do not tell us the ages of enrolled patients, anatomy, risk or suitability for treatment. An unstated ceiling does not imply that older adults enrolled. The age of 80 is a comparison point, not a clinical threshold. Enrolment counts are for the whole study.

## Reproduce the analysis

Use Python 3.12 and curl. In a new virtual environment run the following commands in this directory.

```sh
python analyse.py
python render.py
```

The analysis downloads public data into a local .cache directory. Use a fresh directory to check for source revisions. It writes data.csv, analysis.json and quality-report.txt, including ten rows sampled with seed 161226. The second script builds index.html. Open it directly in a browser. Data are embedded in the page and search works locally.

The published text reflects the dated extract. Check the findings, order and suggested follow-up questions before using a later release. Original data rights remain with the respective publishers.
