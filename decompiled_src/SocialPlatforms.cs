using System;
using UnityEngine;

[Serializable]
public class SocialPlatforms : MonoBehaviourExt
{
	public GameObject button;

	private bool posted;

	private string screenshotFilename;

	private string[] needPermissions;

	public SocialPlatforms()
	{
		screenshotFilename = "winWindowScreenshot.png";
		needPermissions = new string[2] { "publish_actions", "publish_stream" };
	}

	public virtual void Start()
	{
	}
}
