/** A derived PDF is a representation of its source, not a new legal edition. */
export function pdfRepresentationLabel(document){
 return document.representation?.kind==='text_reconstruction'?'PDF-Arbeitsfassung':'Original-PDF';
}

export function pdfRepresentationNote(document){
 return document.representation?.kind==='text_reconstruction'
  ?'Technisch aufbereitete, nichtamtliche Arbeitsfassung. Rastertext wurde durch durchsuchbaren Text ersetzt. Die Förderfassung ist unverändert; das unveränderte Original bleibt separat archiviert.'
  :'';
}

export function pdfResourceURL(document,base){
 const url=new URL(document.url,base);
 if(document.representation)url.searchParams.set('v',document.sha256);
 return url;
}
