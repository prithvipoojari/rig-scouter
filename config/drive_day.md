# Drive-Day Data Contract

> Draft by the project owner. Pending review and correction before implementation.

## 1. Table purpose
The table represents multiple physical drives with details that help determine when it was observed, its capacity and record its failure status.

## 2. Grain
One row represents an observation of a physical drive's details such as model, serial number, date observed, capacity and failure status.

## 3. Primary key
Composite primary key -  Serial number and date observed provide uniqueness.

## 4. Column definitions

| Column | Data type | Nullable | Description | Validation rule |
|Serial Number|Integer|Null value would mean a null entry and therefore rechecking the existing stock|Each row represents a physical drive|Validation only occurs after the physical drive is identified via its serial number, model, date observed, capacity and failure status

## 5. Duplicate handling
1. How will you distinguish an exact duplicate from a conflicting duplicate?
    An exact duplicate can be distinguished from a conflicting duplicate by identifying the failure status. An exact duplicate would be an observation that has the same details of a physical drive but same failure statuses whereas a conflicting duplicate would have different failure statuses across multiple observations.
2. Where will conflicting records be preserved?
    Conflicting records will be preserved separately in a secure, permanent and quarantined database for investigations.
3. Will unresolved conflicting observations participate in failure-rate calculations?
    No.
4. How will someone investigate and resolve the conflict later?
    by querying the temporary database created

## 6. Missing observation handling
A missing observation can also be handled by running the primary key (serial number) against a roster of all the serial numbers provided

## 7. Failure event definition
A failure event is the one that does not meet the businsess requirement
## 8. Invalid record handling
invalid record handling will be flagged as failed in the failure status
## 9. Source and date conventions
source would be the dataset and date convention would be mm/dd/yyyy
