using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class LastGameVideo : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024Start_00241420 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					App.noPauseMenu = true;
					Handheld.PlayFullScreenMovie("LastGameVideo.mp4", Color.black, FullScreenMovieControlMode.Hidden);
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					result = (YieldDefault(3) ? 1 : 0);
					break;
				case 3:
					App.noPauseMenu = false;
					Players.afterLastGameVideo();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		public override IEnumerator<object> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	public virtual IEnumerator Start()
	{
		return new _0024Start_00241420().GetEnumerator();
	}
}
