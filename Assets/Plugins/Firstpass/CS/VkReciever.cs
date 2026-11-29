using UnityEngine;

public class VkReciever : MonoBehaviour
{
	public delegate void VkLoginOkEventHandler();

	public delegate void VkLoginFailedEventHandler();

	public delegate void VkPostOkEventHandler();

	public delegate void VkPostFailedEventHandler();

	public static event VkLoginOkEventHandler VkLoginOk;

	public static event VkLoginFailedEventHandler VkLoginFailed;

	public static event VkPostOkEventHandler VkPostOk;

	public static event VkPostFailedEventHandler VkPostFailed;

	public static void VkLoginOkEvent()
	{
		if (VkReciever.VkLoginOk != null)
		{
			VkReciever.VkLoginOk();
		}
	}

	public static void VkLoginFailedEvent()
	{
		if (VkReciever.VkLoginFailed != null)
		{
			VkReciever.VkLoginFailed();
		}
	}

	public static void VkPostOkEvent()
	{
		if (VkReciever.VkPostOk != null)
		{
			VkReciever.VkPostOk();
		}
	}

	public static void VkPostFailedEvent()
	{
		if (VkReciever.VkPostFailed != null)
		{
			VkReciever.VkPostFailed();
		}
	}

	private void VkLoginOkUnity(string str)
	{
		VkLoginOkEvent();
	}

	private void VkLoginFailedUnity(string str)
	{
		VkLoginFailedEvent();
	}

	private void VkPostOkUnity(string str)
	{
		VkPostOkEvent();
	}

	private void VkPostFailedUnity(string str)
	{
		VkPostFailedEvent();
	}
}
