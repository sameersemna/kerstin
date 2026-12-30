# T023 follow-up — History retention and clear

## Goal

Guarantee 180-day pruning and owner-safe clear/delete behavior.

## Spec

- Prune expired sessions on list/search/get reads.
- Delete/clear only the requested owner.
- VACUUM after deletion/pruning.

## Worker report

- **How tested:** 18 focused history/API tests passed; lint passed.
- **Measurements:** owner-scoped clear leaves other owners; read-time prune removes old rows.
- **New dependencies:** None.
