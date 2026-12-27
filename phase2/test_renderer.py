#!/usr/bin/env python3
"""Offline guard checks for preview attribution and approved assets."""
import json, os, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
def main():
    plan=json.loads((ROOT/'plan.json').read_text())
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
        page=browser.new_page()
        page.add_script_tag(path=str(ROOT/'renderer.js'))
        evidence=page.evaluate('''async plan=>{
          const canvas=document.createElement('canvas');canvas.width=360;canvas.height=640;
          const ctx=canvas.getContext('2d',{alpha:false});
          const shots=structuredClone(plan.shots);
          const sample=document.createElement('canvas');sample.width=55;sample.height=77;
          const sc=sample.getContext('2d');sc.fillStyle='#da9420';sc.fillRect(0,0,55,77);
          const img=new Image();img.src=sample.toDataURL();await img.decode();
          const pair={fixture:img};const inPlan={...plan,shots};
          shots[0].media={assetId:'fixture',status:'pending'};
          const pending=window.MXTMPhase2Renderer.draw(ctx,1,inPlan,pair);
          const first=canvas.toDataURL();
          shots[0].media.status='rejected';
          const rejected=window.MXTMPhase2Renderer.draw(ctx,1,inPlan,pair);
          const rejectedMatches=first===canvas.toDataURL();
          shots[0].media.status='approved';
          const approved=window.MXTMPhase2Renderer.draw(ctx,1,inPlan,pair);
          const approvedDiffers=first!==canvas.toDataURL();
          const missing=window.MXTMPhase2Renderer.draw(ctx,1,inPlan,{});
          return {pending,rejected,rejectedMatches,approved,approvedDiffers,missing,missingMatches:first===canvas.toDataURL()};
        }''',plan)
        browser.close()
    assert evidence['pending']['source']=='procedural_parallax'
    assert evidence['rejected']['source']=='procedural_parallax' and evidence['rejectedMatches']
    assert evidence['missing']['source']=='procedural_parallax' and evidence['missingMatches']
    assert evidence['approved']['source']=='approved_still_single_plane' and evidence['approved']['layers']==1 and evidence['approvedDiffers']
    print('4/4 attribution checks passed: pending, rejected, missing, approved still')
    print(json.dumps(evidence,indent=2))
if __name__=='__main__':main()
