/** Maintainer: node scripts/export_toolkit_pdf.cjs [Chromium executable path]. Requires playwright. */
const {chromium}=require('playwright');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
(async()=>{
 const root=path.resolve(__dirname,'..');
 const browser=await chromium.launch({headless:true,...(process.argv[2]?{executablePath:process.argv[2]}:{})});
 try{
  for(const slug of ['first-meeting','weekly-meeting','family-handbook']){
   const page=await browser.newPage({viewport:{width:1440,height:1000}});
   await page.route(/^https?:/,r=>r.abort());
   await page.goto(pathToFileURL(path.join(root,'assets/toolkit',slug+'.html')).href);
   await page.evaluate(()=>document.fonts.ready);
   await page.emulateMedia({media:'print'});
   await page.pdf({path:path.join(root,'assets/toolkit',slug+'.pdf'),preferCSSPageSize:true,printBackground:true,displayHeaderFooter:false});
   await page.close();
   console.log('Exported colour PDF:',slug);
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
