using System;
using System.Collections;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
[AddComponentMenu("Bots/Switcher")]
public class NeutralBotSwitcher : NeutralBot
{
	public MeshRenderer[] switchers;

	public Material materialOn;

	public Material materialOff;

	private int switcherValue;

	public virtual int getValue(int maxIndex)
	{
		return switcherValue % maxIndex;
	}

	private void visualizeSwitcher()
	{
		int value = getValue(switchers.Length);
		MeshRenderer meshRenderer = null;
		IEnumerator enumerator = switchers.GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is MeshRenderer))
			{
				obj = RuntimeServices.Coerce(obj, typeof(MeshRenderer));
			}
			meshRenderer = (MeshRenderer)obj;
			meshRenderer.sharedMaterial = materialOff;
		}
		meshRenderer = switchers[value];
		meshRenderer.sharedMaterial = materialOn;
	}

	public override void OnRefresh()
	{
	}

	public override void OnInit()
	{
		visualizeSwitcher();
	}

	public override void OnCondition()
	{
		if (UnityEngine.Random.Range(0, 2) != 0)
		{
			switcherValue++;
			visualizeSwitcher();
		}
	}

	public override void DrawGizmos()
	{
		init();
		if (!(tr == null))
		{
			Gizmos.color = Color.red;
			float a = 0.5f;
			Color color = Gizmos.color;
			float num = (color.a = a);
			Color color2 = (Gizmos.color = color);
			Gizmos.DrawSphere(tr.position, 3f);
		}
	}

	public virtual void Main()
	{
	}
}
