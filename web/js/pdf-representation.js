/** A derived PDF is a representation of its source, not a new legal edition. */
export function pdfRepresentationLabel(document){
 const kind=document.pdf_files?.[document.pdf_variant||'source']?.kind||document.representation?.kind;
 return kind&&kind!=='original'?'PDF-Arbeitsfassung':'Original-PDF';
}

export function pdfRepresentationNote(document){
 const active=document.pdf_files?.[document.pdf_variant||'source'];
 if(active?.kind==='compressed')return 'Komprimierte Arbeitsfassung. Bilddetails sind reduziert; feine Bildmerkmale erfordern die hochwertige Quelle. '+(active.limitations||'');
 return document.representation?.kind==='text_reconstruction'
  ?'Technisch aufbereitete, nichtamtliche Arbeitsfassung. Rastertext wurde durch durchsuchbaren Text ersetzt. Die Förderfassung ist unverändert; das unveränderte Original bleibt separat archiviert.'
  :'';
}

export function pdfResourceURL(document,base){
 const url=new URL(document.url,base);
 if(document.representation||document.pdf_files)url.searchParams.set('v',document.sha256);
 return url;
}
