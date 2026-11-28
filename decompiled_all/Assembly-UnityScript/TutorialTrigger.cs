using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class TutorialTrigger : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_hit_00241410 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal TutorialItem _0024item_00241411;

			internal TutorialTrigger _0024self__00241412;

			public _0024(TutorialItem item, TutorialTrigger self_)
			{
				_0024item_00241411 = item;
				_0024self__00241412 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, new WaitForSeconds(_0024self__00241412.timed)) ? 1 : 0);
					break;
				case 2:
					_0024item_00241411.OnTrigger();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal TutorialItem _0024item_00241413;

		internal TutorialTrigger _0024self__00241414;

		public _0024_hit_00241410(TutorialItem item, TutorialTrigger self_)
		{
			_0024item_00241413 = item;
			_0024self__00241414 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024item_00241413, _0024self__00241414);
		}
	}

	public float radius;

	public LayerMask mask;

	public int index;

	private bool worked;

	public float timed;

	public TutorialVideoViewItem triggerVideoView;

	public virtual void Update()
	{
		if (!(Tutorial.instance == null) && !worked && Physics.CheckSphere(transform.position, radius, mask))
		{
			hit();
		}
	}

	public virtual void hit()
	{
		if (Tutorial.lastItem == null || Tutorial.lastItem.index != index)
		{
			return;
		}
		worked = true;
		if (triggerVideoView != null)
		{
			Collider[] array = Physics.OverlapSphere(transform.position, radius, mask);
			int num = 0;
			Collider[] array2 = array;
			int length = array2.Length;
			if (num < length)
			{
				UnitMain unitMain = ((UnitMain)array2[num].GetComponent(typeof(UnitMain))) as UnitMain;
				if (unitMain != null && !unitMain.worker)
				{
					triggerVideoView.Show(unitMain.transform);
				}
			}
		}
		else
		{
			TutorialItem tutorialItem = Tutorial.FindItem(index) as TutorialItem;
			if (tutorialItem != null)
			{
				StartCoroutine(_hit(tutorialItem));
			}
		}
	}

	private IEnumerator _hit(TutorialItem item)
	{
		return new _0024_hit_00241410(item, this).GetEnumerator();
	}
}
