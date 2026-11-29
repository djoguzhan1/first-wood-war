using System;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
[AddComponentMenu("Bots/Animation kill")]
public class NeutralBotAnimationKill : NeutralBot
{
	public Animation animationObject;

	public AnimationClip animationClip;

	public AnimationEvent eventHit;

	public AnimationEvent eventEnd;

	public int layers;

	public Transform checkPoint;

	public float radius;

	public float damage;

	public virtual void OnAnimationEnd()
	{
		animationObject.Stop();
	}

	public virtual void OnAnimationHit()
	{
		if (RuntimeServices.EqualityOperator(typeof(App), null) || RuntimeServices.EqualityOperator(typeof(Players), null) || App.playerId != 1 || !(checkPoint != null))
		{
			return;
		}
		Collider[] array = Physics.OverlapSphere(checkPoint.position, radius, layers);
		if (RuntimeServices.EqualityOperator(array, null))
		{
			return;
		}
		if (array.Length > 0)
		{
			int i = 0;
			Collider[] array2 = array;
			for (int length = array2.Length; i < length; i++)
			{
				UnitInstance unitInstance = ((UnitInstance)array2[i].GetComponent(typeof(UnitInstance))) as UnitInstance;
				if (unitInstance != null)
				{
					UnitCommon unitCommon = ((UnitMain)array2[i].GetComponent(typeof(UnitMain))) as UnitCommon;
					if (unitCommon != null)
					{
						unitCommon.hit(NSView.getViewID(), null, damage, string.Empty, 0f);
					}
					unitCommon = null;
				}
				unitInstance = null;
			}
		}
		array = null;
	}

	public override void OnRefresh()
	{
		if (animationObject == null)
		{
			animationObject = ((Animation)GetComponentInChildren(typeof(Animation))) as Animation;
		}
		if (animationClip != null && animationObject.GetClipCount() != 0)
		{
		}
	}

	public override void OnCondition()
	{
		if (animationObject != null)
		{
			animationObject.Play(animationClip.name, PlayMode.StopAll);
		}
	}

	public override void OnInit()
	{
		OnAnimationEnd();
	}

	public override void DrawGizmos()
	{
		init();
		if (!(tr == null) && !(checkPoint == null))
		{
			Gizmos.color = Color.red;
			float a = 0.5f;
			Color color = Gizmos.color;
			float num = (color.a = a);
			Color color2 = (Gizmos.color = color);
			Gizmos.DrawSphere(checkPoint.position, radius);
		}
	}

	public virtual void Main()
	{
	}
}
