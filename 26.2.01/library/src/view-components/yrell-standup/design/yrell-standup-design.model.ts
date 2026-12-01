import {Injector} from '@angular/core';
import {IViewDesignerComponentModel,RX_STANDARD_PROPS_DEFAULT_VALUES} from '@helix/platform/view/api';
import {IViewComponentDesignSandbox,ViewDesignerComponentModel} from '@helix/platform/view/designer';
import {TextFormControlComponent} from '@helix/platform/shared/components';
import {IYrellStandupProperties} from '../yrell-standup.types';
const defaults:IYrellStandupProperties={...RX_STANDARD_PROPS_DEFAULT_VALUES,name:'Yrell Standup',teamRecord:'',templateRecord:'',profileRecord:'',eventRecord:'',preferredLanguage:'sv'};
export class YrellStandupDesignModel extends ViewDesignerComponentModel implements IViewDesignerComponentModel<IYrellStandupProperties>{constructor(protected injector:Injector,protected sandbox:IViewComponentDesignSandbox){super(injector,sandbox);sandbox.updateInspectorConfig({inspectorSectionConfigs:[{label:'Application record mapping',controls:['name','teamRecord','templateRecord','profileRecord','eventRecord','preferredLanguage'].map(name=>({name,component:TextFormControlComponent,options:{label:name}}))}]});}static getInitialProperties(input?:IYrellStandupProperties){return {...defaults,...input};}}
