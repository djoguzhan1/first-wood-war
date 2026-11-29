using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class TransitionItem : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024start_00241879 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal UIWidget _0024obj_00241880;

			internal int _0024colors_00241881;

			internal float _0024timer_00241882;

			internal float _0024step_00241883;

			internal int _0024from_00241884;

			internal int _0024to_00241885;

			internal float _0024stepTimer_00241886;

			internal float _0024duration_00241887;

			internal TransitionItem _0024self__00241888;

			public _0024(float duration, TransitionItem self_)
			{
				_0024duration_00241887 = duration;
				_0024self__00241888 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241888.duration = _0024duration_00241887;
					_0024obj_00241880 = ((UIWidget)_0024self__00241888.GetComponent(typeof(UIWidget))) as UIWidget;
					if (!_0024obj_00241880)
					{
						goto case 1;
					}
					_0024colors_00241881 = _0024self__00241888.colorOverTime.Length;
					_0024timer_00241882 = 0f;
					_0024step_00241883 = _0024self__00241888.duration / (float)_0024colors_00241881;
					if (_0024colors_00241881 > 0)
					{
						_0024from_00241884 = 0;
						_0024to_00241885 = 1;
						_0024stepTimer_00241886 = 0f;
						goto case 2;
					}
					goto IL_01eb;
				case 2:
					if (_0024timer_00241882 < 1f)
					{
						_0024timer_00241882 += Time.deltaTime / _0024self__00241888.duration;
						_0024stepTimer_00241886 += Time.deltaTime / _0024self__00241888.duration;
						if (!(_0024stepTimer_00241886 <= _0024step_00241883))
						{
							_0024from_00241884++;
							_0024to_00241885++;
							_0024stepTimer_00241886 = 0f;
						}
						if (_0024from_00241884 >= _0024self__00241888.colorOverTime.Length)
						{
							_0024from_00241884--;
						}
						if (_0024to_00241885 >= _0024self__00241888.colorOverTime.Length)
						{
							_0024to_00241885--;
						}
						_0024obj_00241880.color = Color.Lerp(_0024self__00241888.colorOverTime[_0024from_00241884], _0024self__00241888.colorOverTime[_0024to_00241885], _0024stepTimer_00241886);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					goto IL_01eb;
				case 1:
					{
						result = 0;
						break;
					}
					IL_01eb:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal float _0024duration_00241889;

		internal TransitionItem _0024self__00241890;

		public _0024start_00241879(float duration, TransitionItem self_)
		{
			_0024duration_00241889 = duration;
			_0024self__00241890 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024duration_00241889, _0024self__00241890);
		}
	}

	public Color[] colorOverTime;

	private float duration;

	public virtual IEnumerator start(float duration)
	{
		return new _0024start_00241879(duration, this).GetEnumerator();
	}
}
