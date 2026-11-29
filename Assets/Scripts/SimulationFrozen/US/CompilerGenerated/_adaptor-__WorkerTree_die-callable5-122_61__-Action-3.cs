using System;
namespace CompilerGenerated
{
	[Serializable]
	internal sealed class _0024adaptor_0024__WorkerTree_die_0024callable5_0024122_61___0024Action_00243
	{
		protected __WorkerTree_die_0024callable5_0024122_61__ _0024from;

		public _0024adaptor_0024__WorkerTree_die_0024callable5_0024122_61___0024Action_00243(__WorkerTree_die_0024callable5_0024122_61__ from)
		{
			_0024from = from;
		}

		public void Invoke()
		{
			_0024from();
		}

		public static Action Adapt(__WorkerTree_die_0024callable5_0024122_61__ from)
		{
			return new _0024adaptor_0024__WorkerTree_die_0024callable5_0024122_61___0024Action_00243(from).Invoke;
		}
	}
}
