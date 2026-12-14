import {step} from './engine.mjs';import assert from 'node:assert/strict';let r=step([0,0,0,0],[0,0,0,0],20,5,1,2);assert.ok(Math.abs(r.h.reduce((a,b)=>a+b,0)+r.infiltrated-.08)<1e-9);assert.ok(r.h.every(x=>x>=0));
for(const args of [[[0],[0],-1,0,1,1],[[0],[-1],0,0,1,1],[[0,1],[0],0,0,1,1],[[NaN],[0],0,0,1,1]]) assert.throws(()=>step(...args),RangeError);
const slopes=step([4,3,2,1],[.1,.2,.3,.4],20,5,1,2);assert.ok(slopes.h.every(x=>x>=0));assert.ok(Math.abs(slopes.h.reduce((a,b)=>a+b,0)+slopes.infiltrated-1.08)<1e-9);
