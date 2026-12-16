const fs=require('fs');fs.mkdirSync('vendor',{recursive:true});for(const x of ['react','react-dom'])fs.copyFileSync('node_modules/'+x+'/umd/'+x+'.production.min.js','vendor/'+x+'.production.min.js');
