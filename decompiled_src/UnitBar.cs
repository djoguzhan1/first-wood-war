using System;
using UnityEngine;

[Serializable]
public class UnitBar : MonoBehaviourExt
{
	public GameObject go;

	public tk2dSprite barScale;

	public float size;

	public virtual void init()
	{
		go = gameObject;
		size = 20f;
	}

	public virtual void hide()
	{
		go.SetActive(value: false);
	}

	public virtual void show()
	{
		go.SetActive(value: true);
	}

	public virtual void setValue(float proc)
	{
		if (!(proc < 100f))
		{
			barScale.scale = getScale(proc);
			hide();
			return;
		}
		show();
		if (barScale != null)
		{
			if (!(proc > 0f))
			{
				barScale.scale = getScale(0f);
			}
			if (!(proc <= 0f))
			{
				barScale.scale = getScale(proc);
			}
		}
	}

	private Vector3 getScale(float p)
	{
		return new Vector3(p * size / 100f, 2f, 1f);
	}
}
