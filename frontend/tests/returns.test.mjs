import assert from 'node:assert/strict'
import test from 'node:test'
import { amount, estimate } from '../src/returns.ts'

test('Indian scripts, blank and invalid inputs',()=>{
  assert.equal(amount('১২.৫'),12.5)
  assert.equal(amount('२५'),25)
  for(const s of ['','-1','1.2.3']) assert.ok(Number.isNaN(amount(s)))
  assert.equal(estimate(1,20,101,5,60),null)
  assert.equal(estimate(0,20,0,5,60),null)
})
test('saleable weight, profit, loss and missing costs',()=>{
  assert.deepEqual(estimate(2,25,10,1500,45000),{harvest:50,sale:45,income:67500,net:22500,breakEven:1000})
  assert.equal(estimate(2,25,10,900,45000).net,-4500)
  assert.equal(estimate(2,25,100,900,45000).net,-45000)
  assert.ok(Number.isNaN(estimate(1,30,0,300,amount('')).net))
})
