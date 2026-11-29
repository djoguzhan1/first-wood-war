using System;
using UnityEngine;

[Serializable]
public class IntroFww : MonoBehaviourExt
{
	public virtual void Start()
	{
		Handheld.PlayFullScreenMovie("Fww.mp4", Color.black, FullScreenMovieControlMode.CancelOnInput);
	}
}
