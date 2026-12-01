import {Component,Input,ChangeDetectionStrategy} from '@angular/core';
import {YrellStandupDesignModel} from './yrell-standup-design.model';
@Component({standalone:true,selector:'com-yrell-standup-design',changeDetection:ChangeDetectionStrategy.OnPush,template:'<section><strong>Yrell Standup</strong><p>Bind application-owned Team, Template, Profile and Event records in Inspector.</p></section>'})
export class YrellStandupDesignComponent {@Input() model!:YrellStandupDesignModel;}
