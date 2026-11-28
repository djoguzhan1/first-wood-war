using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class EffectItem : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024play_00241748 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal float _0024duration_00241749;

			internal EffectItem _0024self__00241750;

			public _0024(float duration, EffectItem self_)
			{
				_0024duration_00241749 = duration;
				_0024self__00241750 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241750.particleSystem.startLifetime = _0024duration_00241749;
					_0024self__00241750.particleSystem.Simulate(_0024duration_00241749);
					_0024self__00241750.particleSystem.Play();
					result = (Yield(2, new WaitForSeconds(_0024duration_00241749)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241750.StartCoroutine_Auto(_0024self__00241750.stop());
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal float _0024duration_00241751;

		internal EffectItem _0024self__00241752;

		public _0024play_00241748(float duration, EffectItem self_)
		{
			_0024duration_00241751 = duration;
			_0024self__00241752 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024duration_00241751, _0024self__00241752);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024stop_00241753 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal EffectItem _0024self__00241754;

			public _0024(EffectItem self_)
			{
				_0024self__00241754 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241754.particleSystem.Stop();
					_0024self__00241754.transform.position = Misc.Vector3Max;
					result = (Yield(2, new WaitForSeconds(5f)) ? 1 : 0);
					break;
				case 2:
					UnityEngine.Object.Destroy(_0024self__00241754.gameObject);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal EffectItem _0024self__00241755;

		public _0024stop_00241753(EffectItem self_)
		{
			_0024self__00241755 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241755);
		}
	}

	public virtual IEnumerator play(float duration)
	{
		return new _0024play_00241748(duration, this).GetEnumerator();
	}

	public virtual IEnumerator stop()
	{
		return new _0024stop_00241753(this).GetEnumerator();
	}
}
