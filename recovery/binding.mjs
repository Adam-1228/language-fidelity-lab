// Exploratory checks after the timed benchmark. This assumes a separate task receipt.
// A matching receipt limits which resource can be named. It cannot prove completion.
import {readEvent} from "./repair.mjs";
export function checkedPacket(receipt,packet){
  const facts=readEvent(receipt,packet);
  if(!facts||receipt.file!==facts.file||receipt.total!==facts.total)return null;
  return packet;
}
