using System;
using UnityEngine;

[Serializable]
public class UISpriteRandomOnStart : MonoBehaviourExt
{
	public string spriteBase;

	public int startValue;

	public int endValue;

	public UISpriteRandomOnStart()
	{
		spriteBase = string.Empty;
	}

	public virtual void Start()
	{
		(((UISprite)GetComponent(typeof(UISprite))) as UISprite).spriteName = spriteBase + UnityEngine.Random.Range(startValue, endValue + 1);
	}
}
