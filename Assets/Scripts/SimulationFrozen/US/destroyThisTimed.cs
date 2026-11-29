using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class destroyThisTimed : MonoBehaviour
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024destroyAnimation_00241196 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal ParticleSystem _0024pe_00241197;

			internal int _0024_0024184_00241198;

			internal Component[] _0024_0024185_00241199;

			internal int _0024_0024186_00241200;

			internal destroyThisTimed _0024self__00241201;

			public _0024(destroyThisTimed self_)
			{
				_0024self__00241201 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					UnityEngine.Object.Destroy(_0024self__00241201.gameObject, _0024self__00241201.destroyTime + 5f);
					result = (Yield(2, new WaitForSeconds(_0024self__00241201.destroyTime)) ? 1 : 0);
					break;
				case 2:
					_0024_0024184_00241198 = 0;
					_0024_0024185_00241199 = _0024self__00241201.GetComponentsInChildren(typeof(ParticleSystem));
					for (_0024_0024186_00241200 = _0024_0024185_00241199.Length; _0024_0024184_00241198 < _0024_0024186_00241200; _0024_0024184_00241198++)
					{
						((ParticleSystem)_0024_0024185_00241199[_0024_0024184_00241198]).Stop();
					}
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal destroyThisTimed _0024self__00241202;

		public _0024destroyAnimation_00241196(destroyThisTimed self_)
		{
			_0024self__00241202 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241202);
		}
	}

	public float destroyTime;

	public bool stopAnimation;

	public bool autoDestruct;

	public destroyThisTimed()
	{
		destroyTime = 5f;
		autoDestruct = true;
	}

	public virtual void Start()
	{
		if (autoDestruct)
		{
			destroy();
		}
	}

	public virtual void destroy()
	{
		if (stopAnimation)
		{
			StartCoroutine_Auto(destroyAnimation());
		}
		else
		{
			UnityEngine.Object.Destroy(gameObject, destroyTime);
		}
	}

	private IEnumerator destroyAnimation()
	{
		return new _0024destroyAnimation_00241196(this).GetEnumerator();
	}

	public virtual void Main()
	{
	}
}
