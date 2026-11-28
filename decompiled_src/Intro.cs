using System;
using UnityEngine;

[Serializable]
public class Intro : MonoBehaviourExt
{
	public virtual void Start()
	{
		Handheld.PlayFullScreenMovie("Intro.mov", Color.black, FullScreenMovieControlMode.Hidden);
	}
}
