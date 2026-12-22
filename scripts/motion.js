'use strict';

// Route distance is the authoritative state. The recorded soundtrack never moves the car.
class Train {
  constructor(rail) {
    this.rail=rail;
    this.running=false;
    this._target=null;
    this.blend=false;
    this.seek(0);
  }
  get target(){return this._target}
  set target(value){
    this.blend=this.running&&value===null&&this._target!==null;
    this._target=value;
  }
  get arrived(){return this.s>=this.rail.length}
  get speed(){return this.running?this.velocity:0}
  seek(s) {
    this.s=limit(s,0,this.rail.length);
    this.blend=false;
    this.frame=this.rail.pose(this.s);
    this.launch=this.s<.01?0:4;
    this.velocity=this.launch?this.target??this.frame.speed:0;
    if(this.arrived){this.running=false;this.velocity=0;}
  }
  toggle(){
    if(this.arrived)this.seek(0);
    this.running=!this.running;
  }
  advance(dt){
    if(!this.running)return;
    // Use short substeps at sharp decelerations and for low refresh rates.
    for(let left=dt;left>0;left-=1/90){
      const step=Math.min(left,1/90);
      this.launch=Math.min(4,this.launch+step);
      const u=this.launch/4, gain=u*u*(3-2*u);
      const goal=(this.target??this.frame.speed)*gain;
      const braking=Math.sqrt(2*8*(this.rail.length-this.s));
      const next=Math.min(braking, this.target===null&&!this.blend?goal:
        this.velocity+limit(goal-this.velocity,-14*step,10*step));
      if(Math.abs(next-goal)<.01)this.blend=false;
      this.s+=(this.velocity+next)*step*.5;
      this.velocity=next;
      if(this.s>=this.rail.length-.002){this.seek(this.rail.length);break}
      this.frame=this.rail.pose(this.s);
    }
  }
}
