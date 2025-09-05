# TODO List for Fixing Rental Amounts in Reports

## Completed Tasks
- [x] Add `monto` field to `alquiler_venta` model
- [x] Add `monto` field to `alquiler_deuda` model
- [x] Update `homeReportes` view to include rental profits in daily, weekly, monthly calculations
- [x] Update `homeReportes` view to include rental profits in weekly chart data
- [x] Run makemigrations for the model changes
- [x] Run migrate to apply database changes

## Followup Steps
- [ ] Test the purchase registration to ensure no errors with the new monto fields
- [ ] Verify that reports now include rental amounts
- [ ] Check that the weekly chart reflects combined product and rental profits
