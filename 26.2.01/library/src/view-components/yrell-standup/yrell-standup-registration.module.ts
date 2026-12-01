import {NgModule} from '@angular/core';
import {RX_STANDARD_PROPS_DESC,RxViewComponentRegistryService,ViewComponentPropertyType} from '@helix/platform/view/api';
import {YrellStandupComponent} from './runtime/yrell-standup.component';
import {YrellStandupDesignComponent} from './design/yrell-standup-design.component';
import {YrellStandupDesignModel} from './design/yrell-standup-design.model';
@NgModule()
export class YrellStandupRegistrationModule {constructor(registry:RxViewComponentRegistryService){registry.register({type:'com-yrell-standup-meeting',name:'Yrell Standup Meeting',group:'Yrell Standup',icon:'wall',component:YrellStandupComponent,designComponent:YrellStandupDesignComponent,designComponentModel:YrellStandupDesignModel,properties:[...['name','teamRecord','templateRecord','profileRecord','eventRecord','preferredLanguage'].map(name=>({name,type:ViewComponentPropertyType.String,enableExpressionEvaluation:false})),{name:'currentUser',type:ViewComponentPropertyType.String,enableExpressionEvaluation:false},{name:'api',type:ViewComponentPropertyType.Object},...RX_STANDARD_PROPS_DESC]});}}
