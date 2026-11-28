using System;
using MEService;
using UnityEngine;

[Serializable]
public class SkillsContainer : MonoBehaviourExt
{
	public MenuTutorialTrigger menuTutorialTrigger;

	private SkillItem[] items;

	public virtual void OnDisable()
	{
		Service.SaveUserData(Skills.onRegisterUser, MEService.WWW.Method.GetScores);
	}

	public virtual void Awake()
	{
		Component[] componentsInChildren = GetComponentsInChildren(typeof(SkillItem), includeInactive: true);
		items = new SkillItem[componentsInChildren.Length];
		int num = 0;
		int i = 0;
		Component[] array = componentsInChildren;
		for (int length = array.Length; i < length; i++)
		{
			items[num] = (SkillItem)array[i];
			num++;
		}
		componentsInChildren = null;
		onRegisterUser();
	}

	public virtual void updateValueExternal()
	{
		int i = 0;
		SkillItem[] array = items;
		for (int length = array.Length; i < length; i++)
		{
			array[i].updateValue();
		}
		if (menuTutorialTrigger != null && PlayerPrefsExt.GetInt("MenuTutorial7", 0) == 1 && PlayerPrefsExt.GetInt("PlayerLevelPoints", 0) == 0)
		{
			menuTutorialTrigger.OnAction();
		}
	}

	private void onRegisterUser()
	{
		int i = 0;
		SkillItem[] array = items;
		for (int length = array.Length; i < length; i++)
		{
			array[i].save();
		}
	}
}
