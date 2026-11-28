using System;
using UnityEngine;

[Serializable]
public class UIRandomShow : MonoBehaviourExt
{
	public virtual void OnEnable()
	{
		Start();
	}

	public virtual void Start()
	{
		Component[] componentsInChildren = GetComponentsInChildren(typeof(UILabel), includeInactive: true);
		int num = UnityEngine.Random.Range(0, componentsInChildren.Length);
		int num2 = 0;
		int i = 0;
		Component[] array = componentsInChildren;
		for (int length = array.Length; i < length; i++)
		{
			if (num2 == num)
			{
				((UILabel)array[i]).gameObject.SetActive(value: true);
			}
			else
			{
				((UILabel)array[i]).gameObject.SetActive(value: false);
			}
			num2++;
		}
	}
}
