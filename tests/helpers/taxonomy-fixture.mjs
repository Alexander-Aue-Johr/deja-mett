/** Unit-fixture boundary only. Native modal layout is tested separately. */
export {hierarchyGlyph} from '../../web/js/taxonomy-dialog.js';
export class TaxonomyDialogFixture{
 constructor(data,callbacks){this.data=data;this.callbacks=callbacks;this.calls=[];}
 open(args){this.calls.push(args);this.current=args;}
}
