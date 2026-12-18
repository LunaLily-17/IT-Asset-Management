# Manual status transitions

Each cell covers a source row and requested target column. The condition test checks all 36 pairs.

| From / to | Available | Under Maintenance | Assigned | Retired | Disposed | Unknown |
|---|---|---|---|---|---|---|
| Available | Reject | Allow | Reject | Reject | Reject | Reject |
| Under Maintenance | Allow | Reject | Reject | Reject | Reject | Reject |
| Assigned | Reject | Reject | Reject | Reject | Reject | Reject |
| Retired | Reject | Reject | Reject | Reject | Reject | Reject |
| Disposed | Reject | Reject | Reject | Reject | Reject | Reject |
| Unknown | Reject | Reject | Reject | Reject | Reject | Reject |

Returning to Available also requires that no maintenance record for this asset is In Progress. Both permitted changes require an authenticated actor and a nonblank reason of at most 500 characters.
