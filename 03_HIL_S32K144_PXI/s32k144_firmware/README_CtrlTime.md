# CtrlTime: controller execution time via CAN

## What changed (vs s32k144_HIL_PID_CAN1)
- `app_control()` now times `CTRL_Step()` with DWT_CYCCNT, stores microseconds
  in `s_out.ctrl_us` (0 in fault mode). Saturates at 65535us.
- `CANHIL_Send()` takes a new `uint16_t ctrl_us` param, packed into 0x200
  bytes 6-7 (little-endian).
- DBC: `HIL_Cmd.CtrlTime : 48|16@1+ (1,0) [0|65535] "us"` (use PIHIL_ctrltime.dbc)

## LabVIEW side
1. Re-run Deploy with PIHIL_ctrltime.dbc (new alias or overwrite PI_HIL).
2. Add `HIL_Cmd.CtrlTime` to the Signal Input Single-Point signal list.
   Value arrives in microseconds, no scaling needed.
3. Log it per 10ms frame; typical PID should be tens of us.

## Files
- PIHIL_ctrltime.dbc : updated DBC (adds CtrlTime)
- This firmware zip : S32DS project, import and flash as before
