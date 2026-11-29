using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class TutorialTriggerEvent : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_hit_00241415 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal TutorialItem _0024item_00241416;

			internal TutorialTriggerEvent _0024self__00241417;

			public _0024(TutorialItem item, TutorialTriggerEvent self_)
			{
				_0024item_00241416 = item;
				_0024self__00241417 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, new WaitForSeconds(_0024self__00241417.timed)) ? 1 : 0);
					break;
				case 2:
					_0024item_00241416.OnTrigger();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal TutorialItem _0024item_00241418;

		internal TutorialTriggerEvent _0024self__00241419;

		public _0024_hit_00241415(TutorialItem item, TutorialTriggerEvent self_)
		{
			_0024item_00241418 = item;
			_0024self__00241419 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024item_00241418, _0024self__00241419);
		}
	}

	public int index;

	private bool worked;

	private float timed;

	public TutorialTriggerEvent()
	{
		timed = 0.5f;
	}

	public virtual void hit()
	{
		if (worked)
		{
			worked = true;
			TutorialItem tutorialItem = Tutorial.FindItem(index) as TutorialItem;
			if (tutorialItem != null)
			{
				StartCoroutine(_hit(tutorialItem));
			}
		}
	}

	private IEnumerator _hit(TutorialItem item)
	{
		return new _0024_hit_00241415(item, this).GetEnumerator();
	}
}
