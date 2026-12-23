# ACE outcome learning continuity: end-to-end acceptance

Status: integration candidate, not deployed.

## Counterfactual and defects

A system that archives a completed task but keeps the initial hypothesis as
its conclusion can learn exactly the opposite of the verified result.
This was reproduced on the baseline: the prior hypothesis "complete status
proves a usable artifact" was deposited even though the result said
"complete status is insufficient; verify the artifact exists."

A second isolated failure was found when combining prior work:
the actual join-index builder emits absolute paths, while the local
cold-worker capsule refuses them. A qualification-complete archive could
be found and attached yet disappear from the worker's brief. Copying the
workspace to another directory also lost the match. The new path is
verified and normalized before projection. Rebuilding the derived index
on a relocated workspace recovers a canonical local record by safe ID/type
and matching owner; it will not follow the old host path.

## Integration

- Outcome receipt binds the current result snapshot by digest.
- Automatic deposition takes the result's unambiguous text (string or a
  single consistent summary/conclusion/finding), not the starting question.
  The origin is explicit. Missing, stale, foreign or legacy unbound automatic
  results cannot promote as verified long-term rules.
- A new automatically verified experience is rechecked against the source
  result during selection. A changed record conclusion or mismatched result
  digest is rejected even if filenames and original receipt remain.
- Reuse and cold capsule combine the changes previously tested in drafts #14
  and #18; exact citation identity is bound to the current task. The builder
  and gate produce workspace-relative, verified artifact pointers.
- No new scheduler, permission, memory backend, model call or live write.
  Existing rules for explicit curator-supplied conclusions are not replaced;
  legacy records are not silently rewritten. Verification still depends
  on the independent verifier's actual evidence, not on the hash alone.

## End-to-end synthetic acceptance

`ops/test_outcome_learning_continuity.py` executes the actual persisted task
pool, outcome-receipt API, ExperienceDeposition, join-index builder, a copy
to a different workspace root and a rebuild from the copied knowledge
index, real reuse gate, leased cold-worker capsule, local artifact read,
submission port and exact contribution trace. It does not hand-write a
qualified experience record or the join index. A tampered experience
is refused before the legitimate record is restored for the test.

For a controlled delivery verification fixture, the same two status-complete
cases contain one missing and one present file. The baseline executor trusts
status, producing one false acceptance. The deterministic experiment
executor learns the earlier corrected rule through its cold capsule and
checks current file existence; both cases match the independent ground truth
(no false rejection of the present file). Merely citing a reference is not
the acceptance criterion; the observed operation changes. This is an
integrated mechanical test, not a blinded independent model evaluation,
and the "second host" is a separate local directory, not a different physical
device. It proves one path can carry and use the changed result, not that all
ACE memory is portable or that natural model behavior has improved.

## Remaining gate

Real deployment remains unchanged. Test separately on distinct authorized
models and tasks with a blinded control, holdouts, cost/accuracy and user
satisfaction. Only the existing governance boundary admits new experience;
no automatic promotion, widened provider access, or production activation.
A future full chip migration must independently verify all other indexes,
runtime state, private-data boundaries and user-authorized inheritance.
