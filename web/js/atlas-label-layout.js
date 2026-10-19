/** Keep text wrapping stable while its complete label follows the 3D card. */
export function projectedLabelMetrics(worldWidth,worldHeight,projectedWidth){
 const width=Math.max(1,worldWidth),scale=Math.max(.001,projectedWidth/width);
 return {naturalWidth:Math.max(80,width-24),naturalHeight:Math.max(28,worldHeight-12),scale};
}

/** Distance to a projected curve segment, used for forgiving line hover. */
export function segmentDistance(point,a,b){
 const dx=b.x-a.x,dy=b.y-a.y,length=dx*dx+dy*dy;
 const t=length?Math.max(0,Math.min(1,((point.x-a.x)*dx+(point.y-a.y)*dy)/length)):0;
 return Math.hypot(point.x-a.x-t*dx,point.y-a.y-t*dy);
}
