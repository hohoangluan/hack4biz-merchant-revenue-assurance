import test from 'node:test';
import assert from 'node:assert/strict';
import { accountantFixture } from './accountant-harness.mjs';

test('Receipt preview shows balances only for valid rows, no markup from CSV cells', () => {
  const { receipts } = accountantFixture().finora.views;
  const bad = {rows:[{line:2, action:'error', message:'<script>bad()</script>', order_id:'<ORD>'}], can_apply:false};
  const invalid = receipts.preview(bad);
  assert.doesNotMatch(invalid, /<script>|<ORD>|<table/);
  assert.match(invalid, /Chưa ghi nhận dòng nào/);
  const before = {settled_vnd:0,remaining_vnd:931000,pending_vnd:0,max_new_request_vnd:931000};
  const after = {settled_vnd:300000,remaining_vnd:631000,pending_vnd:631000,max_new_request_vnd:0};
  const html = receipts.preview({can_apply:true,rows:[{line:2,action:'add'}],changes:[{order_id:'ORD-00373',before,after}]});
  assert.match(html,/Có thể đề nghị mới.*931\.000đ.*0đ/s);
  assert.match(html,/không chuyển tiền/);
});

test('Pending refunds cannot be requested again and completion is not revenue', () => {
  const { receipts,accountantProposal } = accountantFixture({search:'?principal=ACC-MAI'}).finora.views;
  const order = {payable:931000,collected_vnd:1862000};
  const balance = {settled_vnd:300000,remaining_vnd:631000,pending_vnd:631000,max_new_request_vnd:0};
  const data = {case:{refund_balance:balance,customer_money:true},status:'watching'};
  const html = receipts.balances(data,order);
  assert.match(html,/Đang chờ hoàn.*631\.000đ/s);
  assert.doesNotMatch(html,/Có thể đề nghị hoàn/);
  assert.equal(accountantProposal.ready(data),false);
  Object.assign(balance, {status:'settled',settled_vnd:931000,remaining_vnd:0,pending_vnd:0});
  data.status='resolved';
  const closed = receipts.balances(data,order);
  assert.match(closed,/Đã hoàn đủ/);
  assert.doesNotMatch(closed,/Nhập biên nhận|thu hồi/);
});
